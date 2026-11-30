"""Isolated synthetic AI for actual HTTP/worker/UI integration, never shipped."""
import sys
sys.path.insert(0, '/app/tests')
from unittest.mock import patch
from test_cascade import FakeProvider
from backend.main import ROOT, read_jsonl
from backend.contracts.cascade import SCHEMA, provenance_gate
from ml.cascade.engine import CascadeEngine


class ScenarioProvider:
    def __call__(self, provider, request, sources, schema, timeout, trace_id):
        scenario = request['ticket_ref']
        plans = {'mistral': 'invalid'} if 'second' in scenario else {}
        if 'manual' in scenario:
            plans = {'mistral':'escalate', 'sol':'escalate'}
        return FakeProvider(plans)(provider,request,sources,schema,timeout,trace_id)


def create_ai():
    from backend.ai_service import create_app
    engine = CascadeEngine(read_jsonl(ROOT/'data/kb.jsonl'), SCHEMA, provenance_gate, ScenarioProvider())
    with patch('backend.ai_service.build_engine', return_value=engine):
        return create_app()
