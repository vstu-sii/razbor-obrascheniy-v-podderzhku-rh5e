"""Synthetic-only LAB05 provider for real HTTP/PostgreSQL reliability tests."""

import os
from pathlib import Path
import sys
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, "/app/tests")
from test_cascade import FakeProvider
from ml.cascade.providers import ProviderFailure


class ScenarioProvider:
    def __call__(self, provider, request, sources, schema, timeout, trace_id):
        case = request["ticket_ref"].split(":")[1]
        delay = min(
            0.25, max(0, int(os.environ.get("AUDIT_PROVIDER_DELAY_MS", "40")) / 1000)
        )
        time.sleep(min(delay, timeout))
        plans = {}
        if case == "uc02":
            plans = {"mistral": "clarify"}
        elif case in ("uc03", "uc04"):
            plans = {"mistral": "escalate", "sol": "escalate"}
        elif case == "sol":
            plans = {"mistral": "invalid"}
        elif case == "mistral429" and provider == "mistral":
            error = ProviderFailure("provider_http_error", http_status=429)
            error.metadata["retry_after_seconds"] = 1
            raise error
        elif case == "timeout":
            raise ProviderFailure("provider_transport_or_timeout")
        reply = FakeProvider(plans)(
            provider, request, sources, schema, timeout, trace_id
        )
        # No provider network request was actually sent. Only this test fixture
        # releases the synthetic monetary reservation; production remains strict.
        reply["not_sent"] = True
        reply["usage"] = {"prompt_tokens": 0, "completion_tokens": 0}
        return reply


def create_ai():
    from backend.main import build_engine
    from backend.ai_service import create_app

    engine = build_engine()
    assert engine.mode == "cascade"
    engine.provider = ScenarioProvider()
    with patch("backend.ai_service.build_engine", return_value=engine):
        app = create_app()
    # Unique ticket_ref excludes cache hits, retaining the complete measured path.
    engine.answer_cache = None
    return app
