"""Merge newly acquired news into the existing local evidence index."""
import json

from build_attribution import ARTICLES, EVIDENCE_STORE, import_existing_news, save_records, write_coverage


def main() -> None:
    if EVIDENCE_STORE.is_file():
        with EVIDENCE_STORE.open(encoding="utf-8") as previous:
            for line in previous:
                if line.strip():
                    record = json.loads(line)
                    ARTICLES[record["article_id"]] = record
    import_existing_news()
    save_records()
    write_coverage()


if __name__ == "__main__":
    main()
