"""M4 — Energy transition scenario optimization: scenarios, optimization, planning agent, strategies."""
from fastapi import APIRouter, HTTPException, Query, status
from backend.app.services.m4_stream import stream_planning

from models.m4_optimization import pipeline, services
from models.m4_optimization.agent.graph import GRAPH_NODES
from models.m4_optimization.agent.llm import LLMClient
from models.m4_optimization.agent.tools import tool_catalog
from models.m4_optimization.agent.usage import usage_summary
from models.m4_optimization.data_integration.load_data import DataLoadError
from models.m4_optimization.data_integration.validate_data import DataValidationError
from models.m4_optimization.modeling.demand import DemandPathwayError
from models.m4_optimization.modeling.system import ScenarioDataError, build_system_inputs
from models.m4_optimization.data_integration.repository import get_inputs
from models.m4_optimization.operations.schema import OperationalProblem
from models.m4_optimization.optimization.formulation import describe_formulation
from models.m4_optimization.optimization.solver import SolverUnavailableError
from models.m4_optimization.schemas import (
    AgentMessageRequest, AgentStartRequest, ApprovalRequest, CompareRequest, DecisionRequest,
    OptimizationRequest, ParetoRequest, RejectRequest, RevisionRequest, ScenarioCreate,
    SelectionRequest, SimulationRequest,
)

router = APIRouter(prefix='/api/v1/m4', tags=['M4 Scenario Optimization'])


def _guarded(fn, *args, **kwargs):
    """Run a service call and translate M4 errors into HTTP errors (no silent fallbacks)."""
    try:
        return fn(*args, **kwargs)
    except services.ServiceError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc
    except (ScenarioDataError, DemandPathwayError) as exc:
        raise HTTPException(422, str(exc)) from exc
    except (DataLoadError, DataValidationError) as exc:
        raise HTTPException(503, f'M4 input data problem: {exc}') from exc
    except SolverUnavailableError as exc:
        raise HTTPException(503, f'M4 solver unavailable: {exc}') from exc


# ---------------------------------------------------------------- status and read-only data
@router.get('/health')
def health():
    return pipeline.status()


@router.get('/dashboard')
def dashboard():
    return _guarded(pipeline.dashboard)


@router.get('/energy/reference')
def energy_reference():
    return _guarded(pipeline.energy_reference)


@router.get('/forecast')
def forecast(start: str | None = Query(None, pattern=r'^\d{4}-\d{2}$'), end: str | None = Query(None, pattern=r'^\d{4}-\d{2}$')):
    return _guarded(pipeline.forecast, start, end)


@router.get('/benchmark')
def benchmark(indicator: str | None = None):
    try:
        return _guarded(pipeline.benchmark, indicator)
    except KeyError as exc:
        raise HTTPException(404, exc.args[0]) from exc


@router.get('/data/sources')
def data_sources():
    return _guarded(pipeline.data_sources)


# ---------------------------------------------------------------- scenarios
@router.get('/scenarios')
def list_scenarios():
    return services.list_scenarios()


@router.get('/scenarios/meta')
def scenario_meta():
    return _guarded(pipeline.scenario_meta)


@router.post('/scenarios', status_code=status.HTTP_201_CREATED)
def create_scenario(body: ScenarioCreate):
    return _guarded(services.create_scenario, body.config)


@router.post('/scenarios/validate')
def validate_scenario(body: ScenarioCreate):
    """Validate a scenario against the schema AND the available data; returns its formulation."""
    def check():
        inp = build_system_inputs(get_inputs(), body.config)
        return {'valid': True, 'formulation': describe_formulation(inp), 'demand_meta': inp.demand_meta}
    return _guarded(check)


@router.get('/scenarios/{scenario_id}')
def get_scenario(scenario_id: str):
    s = services.get_scenario(scenario_id)
    if s is None:
        raise HTTPException(404, 'Scenario not found.')
    return s


@router.delete('/scenarios/{scenario_id}', status_code=204)
def delete_scenario(scenario_id: str):
    _guarded(services.delete_scenario, scenario_id)


# ---------------------------------------------------------------- optimization / simulation
def _with_result(run: dict) -> dict:
    return {**services.run_summary(run), 'result': run['result']}


@router.post('/optimization/run', status_code=status.HTTP_201_CREATED)
def run_optimization(body: OptimizationRequest):
    def go():
        cfg, sid = services.resolve_scenario(body.scenario_id, body.scenario)
        return _with_result(services.optimize(cfg, sid, body.objective))
    return _guarded(go)


@router.post('/simulation/run', status_code=status.HTTP_201_CREATED)
def run_simulation(body: SimulationRequest):
    def go():
        cfg, sid = services.resolve_scenario(body.scenario_id, body.scenario)
        return _with_result(services.simulate_scenario(cfg, sid, body.capacity_plan))
    return _guarded(go)


@router.post('/optimization/pareto', status_code=status.HTTP_201_CREATED)
def run_pareto(body: ParetoRequest):
    if body.primary == body.secondary:
        raise HTTPException(422, 'primary and secondary objectives must differ')

    def go():
        cfg, sid = services.resolve_scenario(body.scenario_id, body.scenario)
        return _with_result(services.pareto(cfg, sid, body.primary, body.secondary, body.points))
    return _guarded(go)


@router.get('/optimization')
def list_runs(kind: str | None = None, limit: int = Query(50, ge=1, le=200)):
    return services.list_runs(kind, limit)


@router.get('/optimization/{run_id}')
def get_run(run_id: str):
    return _with_result(_guarded(services.get_run, run_id))


@router.post('/comparison')
def compare(body: CompareRequest):
    return _guarded(lambda: services.compare_runs([services.get_run(rid) for rid in body.run_ids]))


@router.post('/operations/optimize', status_code=status.HTTP_201_CREATED)
def optimize_operations(body: OperationalProblem):
    """Solve one short-term operational problem (MILP) directly, without the agent."""
    return _with_result(_guarded(services.optimize_operations, body))


# ---------------------------------------------------------------- planning agent
@router.get('/agent/info')
def agent_info():
    c = LLMClient()
    usage = usage_summary(1)
    limit = c.s.llm_daily_call_limit
    return {'llm_configured': c.available, 'llm_model': c.model if c.available else None,
            'llm_fallback_models': c.fallback_models if c.available else [],
            'mode': ('llm-assisted' if c.available else 'deterministic (no LLM configured)')
            + (' — daily LLM budget reached, deterministic fallback' if c.available and limit and usage['calls'] >= limit else ''),
            'llm_usage_today': {**usage, 'daily_call_limit': limit or None},
            'problem_types': {'planning': 'long-term capacity expansion (LP)',
                              'operational': 'short-term operation of the existing fleet (MILP, unit commitment)'},
            'workflow_nodes': GRAPH_NODES, 'tools': tool_catalog(),
            'human_gates': ['clarification answers', 'formulation approval', 'preferred option', 'strategy decision']}


@router.post('/agent/requests', status_code=status.HTTP_201_CREATED)
def start_request(body: AgentStartRequest):
    return services.request_dict(_guarded(services.start_request, body.message, body.title))


@router.post('/agent/requests/stream')
def start_request_stream(body: AgentStartRequest):
    return stream_planning(lambda emit: services.request_dict(
        _guarded(services.start_request, body.message, body.title, emit=emit)))


@router.get('/agent/requests')
def list_requests(limit: int = Query(50, ge=1, le=200)):
    return [services.request_dict(r, full=False) for r in services.list_requests(limit)]


@router.get('/agent/requests/{request_id}')
def get_request(request_id: str):
    return services.request_dict(_guarded(services.get_request, request_id))


@router.get('/agent/requests/{request_id}/investigation')
def get_investigation(request_id: str):
    return (_guarded(services.get_request, request_id).get('state') or {}).get('investigation')


@router.post('/agent/requests/{request_id}/message')
def post_message(request_id: str, body: AgentMessageRequest):
    if not (body.message and body.message.strip()) and not body.answers:
        raise HTTPException(422, 'Provide a message or structured answers.')

    def go():
        return services.request_dict(services.post_message(services.get_request(request_id), body.message, body.answers))
    return _guarded(go)


@router.post('/agent/requests/{request_id}/message/stream')
def post_message_stream(request_id: str, body: AgentMessageRequest):
    if not (body.message and body.message.strip()) and not body.answers:
        raise HTTPException(422, 'Provide a message or structured answers.')
    req = _guarded(services.get_request, request_id)
    return stream_planning(lambda emit: services.request_dict(
        _guarded(services.post_message, req, body.message, body.answers, emit=emit)))


@router.post('/agent/requests/{request_id}/approve')
def approve_formulation(request_id: str, body: ApprovalRequest):
    def go():
        return services.request_dict(services.approve_formulation(services.get_request(request_id), body.approve, body.comment))
    return _guarded(go)


@router.post('/agent/requests/{request_id}/approve/stream')
def approve_formulation_stream(request_id: str, body: ApprovalRequest):
    req = _guarded(services.get_request, request_id)
    return stream_planning(lambda emit: services.request_dict(
        _guarded(services.approve_formulation, req, body.approve, body.comment, emit=emit)))


@router.post('/agent/requests/{request_id}/select')
def select_preferred(request_id: str, body: SelectionRequest):
    def go():
        return services.request_dict(services.select_strategy(services.get_request(request_id), body.strategy_id, body.comment))
    return _guarded(go)


# ---------------------------------------------------------------- strategies and decisions
@router.get('/strategies')
def list_strategies(request_id: str | None = None, status_filter: str | None = Query(None, alias='status')):
    return [services.strategy_dict(s) for s in services.list_strategies(request_id, status_filter)]


@router.get('/strategies/reference')
def reference_strategy():
    s = services.reference_strategy()
    return services.strategy_dict(s, full=True) if s else None


@router.get('/strategies/{strategy_id}')
def get_strategy(strategy_id: str):
    def go():
        s = services.get_strategy(strategy_id)
        d = services.strategy_dict(s, full=True)
        run = services.store.get('runs', s['run_id']) if s.get('run_id') else None
        if run:
            res = run.get('result') or {}
            d['run'] = {**services.run_summary(run), 'validation': res.get('validation'), 'solver': res.get('solver'),
                        'formulation': res.get('formulation'), 'provenance': res.get('provenance'),
                        'objective_config': res.get('objective_config'), 'notes': res.get('notes'),
                        'annual': (res.get('results') or {}).get('annual'),
                        'monthly': (res.get('results') or {}).get('monthly')}
        d['decisions'] = services.list_decisions(strategy_id)[::-1]
        d['versions'] = [{'id': x['id'], 'version': x['version'], 'status': x['status']}
                         for x in sorted(services.list_strategies(s['planning_request_id']), key=lambda x: x['version'])
                         if x['key'] == s['key']]
        return d
    return _guarded(go)


@router.post('/strategies/{strategy_id}/approve')
def approve_strategy(strategy_id: str, body: DecisionRequest):
    return services.strategy_dict(_guarded(services.decide, strategy_id, 'approved', body.comment), full=True)


@router.post('/strategies/{strategy_id}/reject')
def reject_strategy(strategy_id: str, body: RejectRequest):
    return services.strategy_dict(_guarded(services.decide, strategy_id, 'rejected', body.reason), full=True)


@router.post('/strategies/{strategy_id}/request-revision')
def request_revision(strategy_id: str, body: RevisionRequest):
    return services.strategy_dict(_guarded(services.decide, strategy_id, 'revision_requested', body.comment), full=True)


@router.get('/decisions')
def decisions(limit: int = Query(200, ge=1, le=500)):
    return services.list_decisions(limit=limit)


@router.get('/history')
def history(limit: int = Query(100, ge=1, le=500)):
    return {'runs': services.list_runs(limit=limit),
            'planning_requests': [services.request_dict(r, full=False) for r in services.list_requests(limit)],
            'scenarios': [s for s in services.list_scenarios() if not s['is_predefined']][:limit],
            'decisions': services.list_decisions(limit=limit)}
