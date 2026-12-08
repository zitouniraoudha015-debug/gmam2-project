"""Application services: orchestrate engine calls and persistence (JSON files, no database).

Routers stay thin (HTTP concerns only); the engine stays persistence-free.
TEIP has no user accounts: records carry no owner and the decision workflow is single-analyst.
"""
from __future__ import annotations

import copy
import time
from typing import Callable

from . import store
from .agent.graph import run_workflow
from .agent.llm import LLMClient, usage_totals
from .data_integration.repository import get_inputs
from .modeling.simulation import simulate
from .modeling.system import build_system_inputs
from .operations.engine import run_operational
from .operations.inputs import build_operational_inputs
from .operations.schema import OperationalProblem
from .optimization.engine import pareto_frontier, run_optimization
from .scenarios.predefined import predefined_scenarios
from .scenarios.schema import ObjectiveConfig, ScenarioConfig
from .store import new_id, now_iso

ACTOR = "analyst"


class ServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


# ================================================================= scenarios
def _predefined() -> list[dict]:
    out = []
    for key, cfg in predefined_scenarios().items():
        out.append({"id": key, "name": cfg.name, "description": cfg.description, "is_predefined": True,
                    "owner_id": None, "config": cfg.model_dump(mode="json"), "created_at": None, "updated_at": None})
    return out


def list_scenarios() -> list[dict]:
    return _predefined() + store.all_docs("scenarios")


def get_scenario(scenario_id: str) -> dict | None:
    return next((s for s in _predefined() if s["id"] == scenario_id), None) or store.get("scenarios", scenario_id)


def create_scenario(cfg: ScenarioConfig) -> dict:
    build_system_inputs(get_inputs(), cfg)  # data-consistency validation (raises ScenarioDataError, DemandPathwayError)
    ts = now_iso()
    return store.put("scenarios", {"id": new_id(), "name": cfg.name, "description": cfg.description,
                                   "is_predefined": False, "owner_id": None, "config": cfg.model_dump(mode="json"),
                                   "created_at": ts, "updated_at": ts})


def delete_scenario(scenario_id: str) -> None:
    s = get_scenario(scenario_id)
    if s is None:
        raise ServiceError("Scenario not found.", 404)
    if s["is_predefined"]:
        raise ServiceError("Predefined scenarios cannot be deleted.", 403)
    store.delete("scenarios", scenario_id)


# ================================================================= runs
RUN_SUMMARY_KEYS = ("id", "kind", "scenario_id", "scenario_name", "owner_id", "planning_request_id", "status",
                    "feasible", "method", "data_status", "summary", "duration_seconds", "created_at")


def run_summary(r: dict) -> dict:
    return {k: r.get(k) for k in RUN_SUMMARY_KEYS}


def get_run(run_id: str) -> dict:
    r = store.get("runs", run_id)
    if r is None:
        raise ServiceError("Run not found.", 404)
    return r


def list_runs(kind: str | None = None, limit: int = 50) -> list[dict]:
    return [run_summary(r) for r in store.all_docs("runs") if not kind or r.get("kind") == kind][:limit]


def save_run(result: dict, kind: str, scenario_id: str | None, scenario_name: str, seconds: float,
             planning_request_id: str | None = None) -> dict:
    summary = None
    if result.get("results"):
        summary = {**result["results"]["summary"], "objective_values": result["results"]["objective_values"]}
    return store.put("runs", {
        "id": new_id(), "kind": kind, "scenario_id": scenario_id, "scenario_name": scenario_name, "owner_id": None,
        "planning_request_id": planning_request_id, "status": result.get("status", "error"),
        "feasible": bool(result.get("feasible")), "method": result.get("method", kind),
        "data_status": result.get("data_status", "UNKNOWN"), "summary": summary, "result": result,
        "duration_seconds": round(seconds, 3), "created_at": now_iso()})


def resolve_scenario(scenario_id: str | None, scenario: ScenarioConfig | None) -> tuple[ScenarioConfig, str | None]:
    if scenario is not None:
        return scenario, scenario_id
    if scenario_id is None:
        raise ServiceError("Provide either scenario_id or scenario.", 422)
    row = get_scenario(scenario_id)
    if row is None:
        raise ServiceError("Scenario not found.", 404)
    return ScenarioConfig.model_validate(row["config"]), row["id"]


def optimize(cfg: ScenarioConfig, scenario_id: str | None, objective: ObjectiveConfig | None) -> dict:
    t0 = time.perf_counter()
    inp = build_system_inputs(get_inputs(), cfg)
    result = run_optimization(inp, objective or cfg.objective)
    return save_run(result, "optimization", scenario_id, cfg.name, time.perf_counter() - t0)


def simulate_scenario(cfg: ScenarioConfig, scenario_id: str | None,
                      capacity_plan: dict[str, dict[int, float]] | None) -> dict:
    t0 = time.perf_counter()
    inp = build_system_inputs(get_inputs(), cfg)
    plan = {(t, int(y)): float(v) for t, ys in (capacity_plan or {}).items() for y, v in ys.items()}
    res = simulate(inp, plan)
    result = {"status": "simulated", "feasible": res["adequate"], "method": "merit_order_simulation",
              "results": res, "scenario": cfg.model_dump(mode="json"), "data_status": inp.data_status,
              "provenance": inp.provenance, "assumptions": inp.assumptions, "demand_meta": inp.demand_meta,
              "baseline_2024": inp.baseline_metrics, "capacity_plan": {f"{t}:{y}": v for (t, y), v in plan.items()},
              "message": "Simulation completed: supply is adequate." if res["adequate"]
              else "Simulation completed: adequacy issues detected (see adequacy_issues)."}
    return save_run(result, "simulation", scenario_id, cfg.name, time.perf_counter() - t0)


def pareto(cfg: ScenarioConfig, scenario_id: str | None, primary: str, secondary: str, points: int) -> dict:
    t0 = time.perf_counter()
    inp = build_system_inputs(get_inputs(), cfg)
    res = pareto_frontier(inp, primary, secondary, points)
    res.update({"scenario": cfg.model_dump(mode="json"), "method": "pareto_epsilon_constraint",
                "feasible": res["status"] == "optimal", "provenance": inp.provenance})
    return save_run(res, "pareto", scenario_id, cfg.name, time.perf_counter() - t0)


def optimize_operations(problem: OperationalProblem) -> dict:
    t0 = time.perf_counter()
    result = run_operational(build_operational_inputs(get_inputs(), problem))
    return save_run(result, "operational", None, problem.name, time.perf_counter() - t0)


def compare_runs(runs: list[dict]) -> dict:
    rows = []
    for r in runs:
        row = {"run_id": r["id"], "scenario_name": r["scenario_name"], "kind": r["kind"], "status": r["status"],
               "feasible": r["feasible"], "data_status": r["data_status"], "method": r["method"]}
        res = (r.get("result") or {}).get("results")
        if res and r["kind"] == "operational":
            row["problem_type"] = "operational"
            row.update({k: res["summary"].get(k) for k in ("operating_cost_musd", "unserved_gwh", "gas_gwh", "imports_gwh",
                                                            "emissions_mt", "min_reserve_margin", "renewable_share")})
        elif res:
            s = res["summary"]
            row.update({k: s.get(k) for k in ("total_cost_npv_musd", "total_investment_musd", "total_emissions_mt",
                                               "final_year_emissions_mt", "renewable_share_final_year",
                                               "gas_share_final_year", "dependence_share_horizon",
                                               "import_share_horizon", "total_new_capacity_mw",
                                               "final_capacity_mw", "emission_change_vs_2024_pct")})
            row["annual"] = [{k: a[k] for k in ("year", "renewable_share", "gas_share", "emissions_mt",
                                                 "investment_musd", "capacity_mw", "total_cost_musd")}
                             for a in res["annual"]]
        rows.append(row)
    statuses = {x["data_status"] for x in rows}
    return {"runs": rows, "data_status": statuses.pop() if len(statuses) == 1 else "MIXED"}




# ================================================================= planning requests (agent)
def request_dict(r: dict, full: bool = True) -> dict:
    st = r.get("state") or {}
    d = {"id": r["id"], "title": r.get("title"), "status": r.get("status"), "owner_id": None, "owner_email": None,
         "created_at": r.get("created_at"), "updated_at": r.get("updated_at"),
         "strategy_ids": st.get("strategy_ids", [])}
    if full:
        d.update({k: st.get(k) for k in ("messages", "trace", "intent", "questions", "investigation", "scenario",
                                         "formulation", "strategy_plan", "assumptions_to_approve", "tradeoffs",
                                         "warnings", "baseline_simulation", "llm", "approval", "admin_feedback",
                                         "understanding", "formulation_validation", "decision_report", "user_selection")})
        d["problem_type"] = st.get("problem_type", "planning")
        d["llm_usage"] = usage_totals(st.get("llm_calls", []))
        d["llm_calls"] = [{k: c.get(k) for k in ("purpose", "model_used", "status", "total_tokens", "seconds", "error")}
                          for c in st.get("llm_calls", [])][-20:]
        if d.get("investigation"):
            inv = dict(d["investigation"])
            inv.pop("results", None)  # raw tool payloads available through /investigation endpoint
            d["investigation"] = inv
    return d


def get_request(request_id: str) -> dict:
    r = store.get("requests", request_id)
    if r is None:
        raise ServiceError("Planning request not found.", 404)
    return r


def list_requests(limit: int = 50) -> list[dict]:
    return store.all_docs("requests", sort_key="updated_at")[:limit]


def _save_request(req: dict) -> dict:
    req["updated_at"] = now_iso()
    return store.put("requests", req)


def _persistable(state: dict) -> dict:
    st = {k: v for k, v in state.items() if k not in ("strategy_result", "user_message", "answers", "stage")}
    return copy.deepcopy(st)


def _llm_info() -> dict:
    c = LLMClient()
    return {"configured": c.available, "model": c.model if c.available else None,
            "fallback_models": c.fallback_models if c.available else []}


def _run(state: dict, req: dict, emit: Callable[[dict], None] | None = None) -> dict:
    client = LLMClient()
    client.request_id = req["id"]
    return run_workflow(state, llm=client, emit=emit)


def start_request(message: str, title: str | None = None, *, emit: Callable[[dict], None] | None = None) -> dict:
    ts = now_iso()
    req = store.put("requests", {"id": new_id(), "title": (title or message[:80]).strip(), "status": "new",
                                 "state": {"messages": [], "trace": [], "warnings": []},
                                 "created_at": ts, "updated_at": ts})
    return post_message(req, message, None, emit=emit)


def post_message(req: dict, message: str | None, answers: dict | None, *, emit: Callable[[dict], None] | None = None) -> dict:
    if req["status"] == "optimizing":
        raise ServiceError("The request is being optimized; wait for the results.", 409)
    if req["status"] == "approved":
        raise ServiceError("A strategy of this request has been approved; start a new planning request.", 409)
    state = copy.deepcopy(req.get("state") or {})
    if message or answers:
        state.setdefault("messages", []).append({"role": "user", "content": message or "", "kind": "text",
                                                 "data": {"answers": answers} if answers else None, "at": now_iso()})
    state.update({"stage": "message", "user_message": message or "", "answers": answers or {}, "llm": _llm_info()})
    out = _run(state, req, emit)
    req["state"] = _persistable(out)
    req["status"] = out.get("status", req["status"])
    return _save_request(req)


def approve_formulation(req: dict, approve: bool, comment: str = "", *, emit: Callable[[dict], None] | None = None) -> dict:
    if req["status"] != "awaiting_approval":
        raise ServiceError(f"Request is '{req['status']}', not awaiting approval.", 409)
    state = copy.deepcopy(req.get("state") or {})
    approval = {"approved": approve, "by": ACTOR, "comment": comment, "at": now_iso()}
    state["approval"] = approval
    state.setdefault("messages", []).append({"role": "user", "kind": "approval", "data": approval, "at": approval["at"],
                                             "content": ("Formulation approved." if approve else "Formulation rejected.")
                                             + (f" {comment}" if comment else "")})
    if not approve:
        state["status"] = "formulation_rejected"
        req["state"], req["status"] = state, "formulation_rejected"
        return _save_request(req)
    previous_state, previous_status = req.get("state"), req["status"]
    req["status"] = "optimizing"
    _save_request(req)
    state.update({"stage": "approved", "llm": _llm_info()})
    try:
        out = _run(state, req, emit)
    except Exception:
        req["status"], req["state"] = previous_status, previous_state  # let the user retry
        _save_request(req)
        raise
    result = out.get("strategy_result") or {}
    rec = (out.get("decision_report") or {}).get("recommendation")
    ids = _store_strategies(req, result, rec["strategy_key"] if rec else None)
    out["strategy_ids"] = ids
    if rec:
        rec["strategy_id"] = next((sid for sid, s in zip(ids, result.get("strategies", [])) if s["key"] == rec["strategy_key"]), None)
    req["state"] = _persistable(out)
    req["status"] = "pending_review" if out.get("status") == "strategies_ready" else out.get("status", "infeasible")
    req["state"]["status"] = req["status"]
    return _save_request(req)


def _store_strategies(req: dict, result: dict, recommended_key: str | None = None) -> list[str]:
    ids = []
    previous: dict[str, dict] = {}
    for s in sorted(store.all_docs("strategies", sort_key="version", reverse=False), key=lambda x: x.get("version", 1)):
        if s["planning_request_id"] == req["id"]:
            previous[s["key"]] = s
    op = result.get("problem_type") == "operational"
    if result.get("status") != "ok" and result.get("base_run"):
        save_run(result["base_run"], "operational" if op else "optimization", None,
                 ("Operational request" if op else "Planning request") + " (infeasible)", 0.0, planning_request_id=req["id"])
    for s in result.get("strategies", []):
        run = s["run"]
        run_row = save_run(run, "operational" if op else "optimization", None, f"{s['name']} — {req['title'][:60]}",
                           sum(x.get("seconds", 0) for x in (run.get("solver") or {}).get("solves", [])),
                           planning_request_id=req["id"]) if run.get("status") != "untested" else None
        prev = previous.get(s["key"])
        status = "pending_review" if s["feasible"] and not s["duplicate_of"] else \
            ("duplicate" if s["feasible"] else ("infeasible" if s["status"] == "infeasible" else s["status"]))
        row = store.put("strategies", {
            "id": new_id(), "planning_request_id": req["id"], "owner_id": None,
            "run_id": run_row["id"] if run_row else None, "key": s["key"], "name": s["name"],
            "strategic_objective": s["strategic_objective"], "version": (prev["version"] + 1) if prev else 1,
            "parent_strategy_id": prev["id"] if prev else None, "status": status, "is_reference": False,
            "feasible": s["feasible"], "duplicate_of": s["duplicate_of"], "superseded_by": None,
            "data_status": run.get("data_status", "UNKNOWN"), "report": s.get("report"),
            "explanation": s.get("explanation"), "problem_type": "operational" if op else "planning",
            "recommended": (s["key"] == recommended_key and status == "pending_review"),
            "selected_by_requester": False, "created_at": now_iso()})
        if prev and prev["status"] in ("pending_review", "revision_requested", "duplicate"):
            prev["status"], prev["superseded_by"] = "superseded", row["id"]
            store.put("strategies", prev)
        ids.append(row["id"])
    return ids


def select_strategy(req: dict, strategy_id: str, comment: str = "") -> dict:
    """Record the option the requester prefers (human decision support); the final decision stays with the analyst."""
    s = store.get("strategies", strategy_id)
    if s is None or s["planning_request_id"] != req["id"]:
        raise ServiceError("Strategy not found in this planning request.", 404)
    if not s["feasible"] or s["duplicate_of"] or s["status"] not in ("pending_review", "approved"):
        raise ServiceError(f"Strategy is '{s['status']}' and cannot be selected.", 409)
    for other in list_strategies(request_id=req["id"]):
        other["selected_by_requester"] = other["id"] == s["id"]
        store.put("strategies", other)
    st = copy.deepcopy(req.get("state") or {})
    rec = (st.get("decision_report") or {}).get("recommendation") or {}
    sel = {"strategy_id": s["id"], "strategy_key": s["key"], "strategy_name": s["name"], "by": ACTOR, "comment": comment,
           "follows_recommendation": rec.get("strategy_key") == s["key"], "at": now_iso()}
    st["user_selection"] = sel
    st.setdefault("messages", []).append({
        "role": "user", "kind": "selection", "data": sel, "at": sel["at"],
        "content": f"Preferred option: {s['name']} (v{s['version']})." + (" This follows the agent's recommendation."
                                                                          if sel["follows_recommendation"] else
                                                                          " This differs from the agent's recommendation.")
        + (f" {comment}" if comment else "") + " The final decision is recorded explicitly through the strategy review."})
    req["state"] = st
    return _save_request(req)


# ================================================================= strategies & decisions
def list_strategies(request_id: str | None = None, status: str | None = None) -> list[dict]:
    return [s for s in store.all_docs("strategies")
            if (not request_id or s["planning_request_id"] == request_id) and (not status or s["status"] == status)]


def get_strategy(strategy_id: str) -> dict:
    s = store.get("strategies", strategy_id)
    if s is None:
        raise ServiceError("Strategy not found.", 404)
    return s


def reference_strategy() -> dict | None:
    return next((s for s in store.all_docs("strategies") if s.get("is_reference")), None)


def strategy_dict(s: dict, full: bool = False) -> dict:
    d = {"id": s["id"], "planning_request_id": s["planning_request_id"], "owner_id": None, "run_id": s.get("run_id"),
         "key": s["key"], "name": s["name"], "strategic_objective": s.get("strategic_objective", ""),
         "version": s["version"], "parent_strategy_id": s.get("parent_strategy_id"), "status": s["status"],
         "is_reference": bool(s.get("is_reference")), "feasible": s["feasible"], "duplicate_of": s.get("duplicate_of"),
         "superseded_by": s.get("superseded_by"), "data_status": s.get("data_status"), "created_at": s.get("created_at"),
         "problem_type": s.get("problem_type") or "planning", "recommended": bool(s.get("recommended")),
         "selected_by_requester": bool(s.get("selected_by_requester")),
         "headline": (s.get("report") or {}).get("headline")}
    if full:
        d.update({"report": s.get("report"), "explanation": s.get("explanation")})
    return d


def decision_dict(d: dict, strategy: dict | None = None) -> dict:
    return {"id": d["id"], "strategy_id": d["strategy_id"], "strategy_version": d["strategy_version"],
            "strategy_name": strategy["name"] if strategy else None, "admin_id": None, "admin_email": d.get("admin_email", ACTOR),
            "decision": d["decision"], "comment": d.get("comment", ""), "created_at": d["created_at"]}


def list_decisions(strategy_id: str | None = None, limit: int = 200) -> list[dict]:
    out = []
    for d in store.all_docs("decisions", reverse=strategy_id is None):
        if strategy_id and d["strategy_id"] != strategy_id:
            continue
        out.append(decision_dict(d, store.get("strategies", d["strategy_id"])))
    return out[:limit]


def _record(s: dict, decision: str, comment: str) -> None:
    store.put("decisions", {"id": new_id(), "strategy_id": s["id"], "strategy_version": s["version"],
                            "admin_email": ACTOR, "decision": decision, "comment": comment, "created_at": now_iso()})


REVIEWABLE = ("pending_review",)


def decide(strategy_id: str, decision: str, comment: str) -> dict:
    strategy = get_strategy(strategy_id)
    if strategy["status"] not in REVIEWABLE:
        raise ServiceError(f"Strategy is '{strategy['status']}' and cannot be reviewed.", 409)
    if not strategy["feasible"]:
        raise ServiceError("Only feasible, validated strategies can be reviewed.", 409)
    req = store.get("requests", strategy["planning_request_id"])
    if decision == "approved":
        operational = (strategy.get("problem_type") or "planning") == "operational"
        if not operational:  # one long-term planning reference at a time; operating plans do not replace it
            for old in store.all_docs("strategies"):
                if old.get("is_reference"):
                    old["is_reference"] = False
                    store.put("strategies", old)
                    _record(old, "reference_superseded", f"Planning reference replaced by strategy {strategy['id']} "
                                                         f"({strategy['name']} v{strategy['version']}).")
        strategy["status"], strategy["is_reference"] = "approved", not operational
        _record(strategy, "approved", comment)
        if req:
            req["status"] = "approved"
            st = copy.deepcopy(req.get("state") or {})
            st["status"] = "approved"
            st.setdefault("messages", []).append({
                "role": "admin", "kind": "decision", "at": now_iso(), "data": None,
                "content": f"Strategy '{strategy['name']}' (v{strategy['version']}) was approved "
                           + ("as the operating plan (decision support only; nothing is executed automatically)."
                              if operational else "as the planning reference.")
                           + (f" Comment: {comment}" if comment else "")})
            req["state"] = st
    elif decision == "rejected":
        if len(comment.strip()) < 5:
            raise ServiceError("A rejection reason of at least 5 characters is required.", 422)
        strategy["status"] = "rejected"
        _record(strategy, "rejected", comment.strip())
        if req:
            remaining = [s for s in list_strategies(request_id=req["id"], status="pending_review") if s["id"] != strategy["id"]]
            if not remaining and req["status"] == "pending_review":
                req["status"] = "rejected"
    elif decision == "revision_requested":
        if len(comment.strip()) < 5:
            raise ServiceError("Explain the requested revision (at least 5 characters).", 422)
        strategy["status"] = "revision_requested"
        _record(strategy, "revision_requested", comment.strip())
        if req:
            req["status"] = "revision_requested"
            st = copy.deepcopy(req.get("state") or {})
            st["status"] = "revision_requested"
            st["admin_feedback"] = {"strategy_id": strategy["id"], "comment": comment.strip(), "by": ACTOR, "at": now_iso()}
            st.setdefault("messages", []).append({"role": "admin", "kind": "revision_request", "data": st["admin_feedback"],
                                                  "at": st["admin_feedback"]["at"],
                                                  "content": f"Revision requested for '{strategy['name']}': {comment.strip()}"})
            req["state"] = st
    else:
        raise ServiceError("Unknown decision.", 422)
    store.put("strategies", strategy)
    if req:
        _save_request(req)
    return strategy
