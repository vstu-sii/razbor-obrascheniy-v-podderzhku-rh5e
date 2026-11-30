"""Dependency failures are retryable, programming mistakes are not hidden."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch
import psycopg
from fastapi.testclient import TestClient
from backend.main import store_module


class DatabaseFailures(unittest.TestCase):
    def test_connection_loss_during_query_does_not_expose_driver_details(self):
        connection = MagicMock()
        connection.execute.side_effect = psycopg.OperationalError(
            "synthetic-private-connection-details"
        )
        with patch("psycopg.connect", return_value=connection):
            with self.assertRaises(store_module.DatabaseUnavailable) as result:
                with store_module.open_store(
                    "postgresql://synthetic@127.0.0.1/test"
                ) as c:
                    c.execute("SELECT 1")
        self.assertEqual(str(result.exception), "Database temporarily unavailable")
        connection.close.assert_called_once()

    def test_commit_loss_is_retryable(self):
        connection = MagicMock()
        connection.__exit__.side_effect = psycopg.OperationalError(
            "synthetic-commit-lost"
        )
        with patch("psycopg.connect", return_value=connection):
            with self.assertRaises(store_module.DatabaseUnavailable):
                with store_module.open_store("postgresql://synthetic@127.0.0.1/test"):
                    pass

    def test_programming_errors_remain_visible(self):
        connection = MagicMock()
        connection.execute.side_effect = psycopg.ProgrammingError(
            "synthetic-invalid-query"
        )
        with patch("psycopg.connect", return_value=connection):
            with self.assertRaises(psycopg.ProgrammingError):
                with store_module.open_store(
                    "postgresql://synthetic@127.0.0.1/test"
                ) as c:
                    c.execute("invalid SQL")

    def test_ai_guard_returns_retryable_503_on_database_failure(self):
        from backend import ai_service

        engine = SimpleNamespace(mode="cascade", kb=[])
        with (
            patch.dict("os.environ", SERVICE_TOKEN="synthetic-service"),
            patch.object(ai_service, "build_engine", return_value=engine),
        ):
            with TestClient(
                ai_service.create_app(), raise_server_exceptions=False
            ) as client:
                with patch.object(
                    ai_service.Queue,
                    "claim_inference",
                    side_effect=ai_service.store_module.DatabaseUnavailable(
                        "Database temporarily unavailable"
                    ),
                ):
                    response = client.post(
                        "/internal/inference",
                        headers={"Authorization": "Bearer synthetic-service"},
                        json={
                            "input": {
                                "request_id": "r",
                                "ticket_ref": "t",
                                "ticket_text": "Счёт",
                                "history": [],
                                "kb_version": "v1",
                            },
                            "timeout": 1,
                            "provider": "mistral",
                            "job_id": "job",
                            "claim_id": "claim",
                        },
                    )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.headers["retry-after"], "5")
        self.assertEqual(
            response.json(), {"detail": "Database temporarily unavailable"}
        )
