"""
Build an influence dossier for every M2 anomaly episode.

Run:
python scripts\\build_episode_report.py --embedder hash --top-k 8

Optional:
python scripts\\build_episode_report.py --embedder qwen --top-k 10

Input:
data/processed/
data/raw/news/articles.jsonl
data/raw/acled_tunisia.csv

Output:
outputs/episode_influence_report.md
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config.paths import INTERIM_DIR, OPERATIONAL_CSV, POLICY_CSV, RAW_DIR, SCRAPED_DIR, load_diagnostic_env, report_dir
sys.path.insert(0, str(ROOT.parent))

from src.event_analysis.attribution import LABEL
from src.event_analysis.operational_events import (
    load_operational_events,
    operational_in_window
)
from src.event_analysis.policy_events import (
    events_in_window,
    load_policy_events
)
from src.event_analysis.episode_report import (
    POLICY_QUERY,
    POLICY_TAGS,
    SERIES_QUERY,
    climate_detail,
    economy_detail,
    geopolitics_detail,
    load_raw_acled,
    render_episode,
    tag_text
)
from src.event_analysis.severity import TIER_ORDER
from src.feature_engineering.calendar_islamic import (
    monthly_religious_calendar
)

from src.rag.retriever import (
    Document,
    HashingEmbedder,
    HybridRetriever
)

# ---------------------------------------------------------
# Arguments and paths
# ---------------------------------------------------------

parser = argparse.ArgumentParser()
parser.add_argument(
    "--embedder",
    default="hash",
    choices=["hash", "qwen"]
)
parser.add_argument("--top-k", type=int, default=8)
parser.add_argument("--narrative", action="store_true")
parser.add_argument("--max-llm-calls", type=int, default=45)

args = parser.parse_args()
load_diagnostic_env()

P = SCRAPED_DIR
RAW = RAW_DIR
OUT = report_dir()

OUT.mkdir(parents=True, exist_ok=True)


def read_processed(filename, **kwargs):
    path = P / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run build_attribution.py first."
        )

    return pd.read_csv(path, **kwargs)


# ---------------------------------------------------------
# Load M2 and attribution data
# ---------------------------------------------------------

episodes = read_processed(
    "anomaly_episodes.csv",
    parse_dates=["start", "end", "window_start", "window_end"]
).set_index("episode_id", drop=False)

evidence = read_processed(
    "attribution_episodes.csv",
    parse_dates=["start", "end"]
).set_index("episode_id", drop=False)

windows = read_processed(
    "anomaly_windows.csv",
    parse_dates=["month"]
)

tests = read_processed("attribution_class_tests.csv")

climate = read_processed("climate_monthly_index.csv")
economy = read_processed("economic_monthly_index.csv")
acled_index = read_processed("acled_monthly_index.csv")

context_path = P / "economic_episode_context.csv"

if context_path.exists():
    economic_context = pd.read_csv(
        context_path
    ).set_index("episode_id")
else:
    economic_context = pd.DataFrame()

raw_acled_path = RAW / "acled_tunisia.csv"

if raw_acled_path.exists():
    raw_acled = load_raw_acled(str(raw_acled_path))
else:
    raw_acled = pd.DataFrame()

# ---------------------------------------------------------
# Configure retrieval embeddings
# ---------------------------------------------------------

embedder = HashingEmbedder()

if args.embedder == "qwen":
    from src.nlp.embeddings import encode_texts

    def qwen_embed(texts):
        result = encode_texts(list(texts))
        return result.vectors

    embedder = qwen_embed

retriever = HybridRetriever(embedder)

narrator = None
if args.narrative:
    from src.event_analysis.llm_narrative import NarrativeClient
    narrator = NarrativeClient(OUT / "narrative_cache.json", args.max_llm_calls)

# ---------------------------------------------------------
# Load the unified evidence store
# ---------------------------------------------------------

# Unified evidence store: derived file written by build_attribution.py (data/interim/). Falls back to the raw
# scraped news only if it has not been built yet, and says so.
article_path = INTERIM_DIR / "evidence_store.jsonl"
if not article_path.exists():
    print("WARNING: data/interim/evidence_store.jsonl not found (run build_attribution.py); using raw news only")
    article_path = RAW / "news" / "articles.jsonl"
article_count = 0


def load_evidence_store(path):
    records = []

    if not path.exists():
        print("WARNING: evidence store does not exist:", path)
        return records

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                print(
                    f"WARNING: invalid JSON at line {line_number}"
                )
                continue

            title = item.get("title") or ""
            body = item.get("text") or title

            if not title and not body:
                continue

            published = None

            try:
                published = date.fromisoformat(
                    str(item.get("published", ""))[:10]
                )
            except Exception:
                pass

            # Include both title and extracted text in the searchable content.
            searchable_text = title + "\n" + body

            metadata = {
                **item,
                "publisher": item.get("publisher")
                or item.get("source", ""),
                "url": item.get("url", ""),
                "source": item.get("source", "unknown"),
                "document_type": item.get("document_type", "unknown")
            }

            records.append(
                Document(
                    item.get("article_id") or str(line_number),
                    searchable_text,
                    published,
                    metadata["source"],
                    item.get("language", ""),
                    metadata
                )
            )

    return records


documents = load_evidence_store(article_path)

if documents:
    retriever.add(documents)
    article_count = len(retriever.docs)

print("Evidence documents loaded:", article_count)


# ---------------------------------------------------------
# Class-level statistical interpretation
# ---------------------------------------------------------

def class_note(series, subset="all"):
    table = tests[
        (tests["series"] == series)
        & (tests["subset"] == subset)
    ]

    significant = []

    for row in table.itertuples():
        if pd.notna(row.p_holm) and row.p_holm < 0.05:
            significant.append(row.driver)

    group = (
        "all"
        if subset == "all"
        else "confirmed and strong"
    )

    if significant:
        return (
            f"Across {group} {series} anomalies, "
            f"{', '.join(significant)} is statistically associated "
            "with anomaly months (Holm-adjusted p < 0.05). "
            "This is an association, not proof of causality."
        )

    return (
        f"Across {group} {series} anomalies, no available driver "
        "passed the group-level Holm-adjusted significance threshold."
    )


# ---------------------------------------------------------
# Robustness check: exclude 2020-2023
# ---------------------------------------------------------

period_confounded = set()
sensitivity_path = P / "attribution_sensitivity.csv"
sensitivity_checked = sensitivity_path.exists()

if sensitivity_checked:
    sensitivity = pd.read_csv(sensitivity_path)

    significant_tests = tests[
        (tests["subset"] == "all")
        & (tests["p_holm"] < 0.05)
    ]

    for row in significant_tests.itertuples():
        candidate = sensitivity[
            (sensitivity["scenario"] == "excl_2020_2023")
            & (sensitivity["series"] == row.series)
            & (sensitivity["driver"] == row.driver)
        ]

        if candidate.empty:
            period_confounded.add((row.series, row.driver))
            continue

        result = candidate.iloc[0]

        robust = (
            pd.notna(result["p_holm"])
            and result["p_holm"] < 0.05
            and result["observed_mean"] > result["null_mean"]
        )

        if not robust:
            period_confounded.add((row.series, row.driver))


reverse_labels = {
    value: key for key, value in LABEL.items()
}


def relabel_evidence(row):
    if "consistent_with" not in evidence.columns:
        return row.evidence_level

    supported = [
        item for item in str(row.consistent_with).split(";")
        if item and item != "nan"
    ]

    removed = [
        item for item in supported
        if (row.series, reverse_labels.get(item))
        in period_confounded
    ]

    if not removed:
        return row.evidence_level

    kept = [item for item in supported if item not in removed]

    if kept:
        base = "CONSISTENT_WITH_" + "+".join(
            item.upper() for item in kept
        )
    else:
        base = "UNEXPLAINED_BY_AVAILABLE_DRIVERS"

    return (
        base
        + ";PERIOD_CONFOUNDED_"
        + "+".join(item.upper() for item in removed)
    )


if "evidence_level" in evidence.columns:
    evidence["evidence_level"] = evidence.apply(
        relabel_evidence, axis=1
    )


# ---------------------------------------------------------
# Retrieval helpers
# ---------------------------------------------------------

def series_query(series):
    base = SERIES_QUERY.get(
        series,
        "Tunisia electricity energy production consumption"
    )

    return (
        base
        + " Tunisia STEG electricity energy natural gas "
        "industrial production tourism inflation exchange rate"
    )


def search_evidence(query, start, end, k):
    if article_count == 0:
        return []

    try:
        return retriever.search(
            query,
            k=k,
            start=start,
            end=end
        )
    except Exception as exc:
        print("WARNING: retrieval failed:", exc)
        return []


def hit_to_dict(document, score):
    metadata = document.meta or {}

    title = str(document.text).splitlines()[0][:300]

    try:
        tags = tag_text(document.text)
    except Exception:
        tags = []

    published = (
        document.published.isoformat()
        if document.published else "date unknown"
    )

    return {
        "published": published,
        "title": title,
        "publisher": metadata.get("publisher"),
        "url": metadata.get("url"),
        "source": metadata.get("source"),
        "document_type": metadata.get("document_type"),
        "tags": tags,
        "score": float(score)
    }


# ---------------------------------------------------------
# Data coverage report
# ---------------------------------------------------------

def coverage_section():
    counts = {}

    if article_path.exists():
        for line in article_path.read_text(
            encoding="utf-8"
        ).splitlines():

            try:
                item = json.loads(line)
            except Exception:
                continue

            year = str(item.get("published", ""))[:4]
            source = item.get("source", "unknown")

            if not year.isdigit():
                continue

            key = (year, source)
            counts[key] = counts.get(key, 0) + 1

    episode_years = (
        pd.Series(episodes["start"].dt.year)
        .value_counts()
        .to_dict()
    )

    if len(episodes):
        years = range(
            int(episodes["start"].dt.year.min()),
            int(episodes["start"].dt.year.max()) + 1
        )
    else:
        years = []

    lines = [
        "## Data coverage and limitations",
        "",
        "News and institutional documents are candidate evidence. "
        "Temporal alignment does not establish causality.",
        "",
        "| Year | Episodes | Google News | Media Cloud | Official evidence | Total |",
        "|---|---:|---:|---:|---:|---:|"
    ]

    for year in years:
        google = counts.get((str(year), "google_news_rss"), 0)
        media = counts.get((str(year), "media_cloud"), 0)

        official = sum(
            value
            for (record_year, source), value in counts.items()
            if record_year == str(year)
            and source not in ("google_news_rss", "media_cloud")
        )

        total = google + media + official

        lines.append(
            f"| {year} | {episode_years.get(year, 0)} "
            f"| {google} | {media} | {official} | {total} |"
        )

    lines += [
        "",
        "- Google News and Media Cloud records are headlines and metadata "
        "unless document text was extracted.",
        "- BCT, INS, STEG, Ministry and JORT records depend on successful "
        "downloads and text extraction.",
        "- Check source_collection_log.csv for failures.",
        "- Downloaded documents are not automatically numerical indicators.",
        "- Annual GDP, inflation or unemployment values must not be "
        "forward-filled into monthly observations without an explicit "
        "methodological decision.",
        "- ACLED coverage depends on the dates and geographic completeness "
        "of the supplied export.",
        "- Missing plant outages, maintenance, fuel interruptions and grid "
        "events may explain anomalies not represented in these sources.",
        "- Non-significance does not prove that a driver had no effect.",
        ""
    ]

    return lines


# ---------------------------------------------------------
# Load policy and operational event records
# ---------------------------------------------------------

try:
    policy_events = load_policy_events(POLICY_CSV)
except Exception as exc:
    print("WARNING: policy events unavailable:", exc)
    policy_events = []

try:
    operational_events = load_operational_events(OPERATIONAL_CSV)
except Exception as exc:
    print("WARNING: operational events unavailable:", exc)
    operational_events = pd.DataFrame()


# ---------------------------------------------------------
# Generate episode dossiers
# ---------------------------------------------------------

final_labels = {}
report = [
    "# Influences on electricity consumption and production anomalies — Tunisia",
    "",
    "Each dossier covers the anomaly window and preceding lead period.",
    "Evidence is aligned in time; it is not proof of causality.",
    "",
    f"Evidence records loaded into retrieval: {article_count}.",
    f"Embedding method: {args.embedder}.",
    ""
]

report += coverage_section()

verified_count = 0

if len(operational_events) and "verified" in operational_events:
    verified_count = int(operational_events["verified"].sum())

report += [
    f"Operational events on record: {len(operational_events)} "
    f"({verified_count} verified).",
    ""
]


for series in ("consommation", "production"):

    subset = evidence[evidence["series"] == series]
    tier_counts = subset["severity_tier"].value_counts()

    report += [
        f"## {series.capitalize()}",
        "",
        "Episodes by M2 severity: "
        + ", ".join(
            f"{tier} {int(tier_counts.get(tier, 0))}"
            for tier in TIER_ORDER
        ) + ".",
        "",
        class_note(series),
        "",
        class_note(series, "confirmed_or_strong"),
        ""
    ]

    for tier in TIER_ORDER:

        selected = subset[
            subset["severity_tier"] == tier
        ].sort_values("start")

        if len(selected):
            report.append(
                f"### {tier.upper()} anomalies ({len(selected)})"
            )
            report.append("")

        for episode_id in selected["episode_id"]:

            episode = episodes.loc[episode_id]
            episode_evidence = evidence.loc[episode_id]

            months = pd.DatetimeIndex(
                windows[
                    windows["episode_id"] == episode_id
                ]["month"]
            )

            # Search from two months before the anomaly window
            # through two months after its end.
            start = (
                episode["window_start"]
                - pd.DateOffset(months=2)
            ).date()

            end = (
                episode["window_end"]
                + pd.DateOffset(months=2)
            ).date()

            # General energy/economic search
            hits = search_evidence(
                series_query(series),
                start,
                end,
                args.top_k
            )

            news = [
                hit_to_dict(document, score)
                for document, score in hits
            ]

            # Policy/geopolitical search
            policy_hits = search_evidence(
                POLICY_QUERY,
                start,
                end,
                80
            )

            policy_news = []

            for document, score in policy_hits:
                try:
                    tags = set(tag_text(document.text))
                except Exception:
                    tags = set()

                relevant_tags = POLICY_TAGS & tags

                if relevant_tags:
                    item = hit_to_dict(document, score)
                    item["tags"] = sorted(relevant_tags)
                    policy_news.append(item)

                if len(policy_news) >= 5:
                    break

            # Policy event calendar
            try:
                policy_in_period = events_in_window(
                    policy_events,
                    episode["window_start"],
                    episode["window_end"] + pd.offsets.MonthEnd(0)
                )
            except Exception:
                policy_in_period = []

            # Operational events
            try:
                operational_in_period = operational_in_window(
                    operational_events,
                    episode["window_start"],
                    episode["window_end"] + pd.offsets.MonthEnd(0),
                    series
                )
            except Exception:
                operational_in_period = []

            current_evidence = episode_evidence.copy()

            if any(
                event.get("verified", False)
                for event in operational_in_period
            ):
                level = str(current_evidence["evidence_level"])

                if level.startswith("UNEXPLAINED"):
                    current_evidence["evidence_level"] = (
                        "CONSISTENT_WITH_OPERATIONAL_EVENT"
                    )
                else:
                    current_evidence["evidence_level"] = (
                        level + "+OPERATIONAL_EVENT"
                    )

            final_labels[episode_id] = current_evidence["evidence_level"]

            # Economic context
            if (
                len(economic_context)
                and episode_id in economic_context.index
            ):
                context = economic_context.loc[episode_id]
            else:
                context = None

            economic = economy_detail(
                economy,
                context,
                months
            )

            # Religious calendar effects
            try:
                calendar = monthly_religious_calendar(months)

                calendar_columns = [
                    column for column in
                    ("ramadan_share", "eid_share")
                    if column in calendar.columns
                ]

                if calendar_columns:
                    calendar_means = (
                        calendar[calendar_columns]
                        .mean()
                        .to_dict()
                    )
                    economic = {
                        **economic,
                        **calendar_means
                    }

            except Exception as exc:
                print("WARNING: calendar context:", exc)

            # Render the existing project's episode template
            rendered = render_episode(
                episode,
                current_evidence,
                windows,
                climate_detail(climate, months),
                economic,
                geopolitics_detail(
                    raw_acled,
                    acled_index,
                    months
                ),
                news,
                class_note(series),
                policy_in_period,
                policy_news,
                operational_in_period
            )

            report.append(rendered)

            if narrator:
                text = narrator.narrate(episode_id, rendered, news, policy_news)
                if text:
                    report += [
                        "",
                        "**Narrative summary (LLM-generated; not a causal finding)**",
                        "",
                        text,
                        ""
                    ]

            

            # Add explicit source links for retrieved evidence.
            if news:
                report += [
                    "",
                    "**Retrieved source records**",
                    ""
                ]

                for item in news:
                    source_line = (
                        f"- {item['published']} | "
                        f"{item['source']} | "
                        f"{item['title']}"
                    )

                    if item.get("publisher"):
                        source_line += (
                            f" | Publisher: {item['publisher']}"
                        )

                    if item.get("url"):
                        source_line += f" | {item['url']}"

                    report.append(source_line)

                report.append("")


# ---------------------------------------------------------
# Write final report
# ---------------------------------------------------------

# One file per embedder so a later run never overwrites an earlier one; episode_influence_report.md is a copy of the latest run.
output = OUT / f"episode_influence_report_{args.embedder}.md"

output.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\n========================================")
print("EPISODE REPORT GENERATED")
print("========================================")
print("Episodes:", len(episodes))
print("Evidence records:", article_count)
print("Output:", output)
(OUT / "episode_influence_report.md").write_bytes(output.read_bytes())   # latest run
print("Also copied to:", OUT / "episode_influence_report.md")
episode_rows = evidence.copy()
episode_rows["evidence_level"] = episode_rows["episode_id"].map(final_labels)
episode_rows.to_csv(OUT / "episodes.csv", index=False)