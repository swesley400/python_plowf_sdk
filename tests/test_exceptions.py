"""
Testes das exceções do SDK Plowf
"""

import pytest
import responses

from plowf import (
    PlowfClient,
    PlowfConfig,
    PlowfError,
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    ValidationError,
    ServerError,
)
from plowf.config import BASE_URL


class TestExceptions:
    """Testes para as exceções do SDK."""

    @responses.activate
    def test_authentication_error(self):
        """Testa erro de autenticação (401)."""
        responses.add(
            responses.GET,
            f"{BASE_URL}/payments",
            json={"message": "Unauthenticated"},
            status=401,
        )

        client = PlowfClient(PlowfConfig(api_key="invalid_key"))

        with pytest.raises(AuthenticationError) as exc_info:
            client.payments.list()

        assert exc_info.value.status == 401
        assert exc_info.value.code == "UNAUTHENTICATED"

    @responses.activate
    def test_authorization_error(self):
        """Testa erro de autorização (403)."""
        responses.add(
            responses.GET,
            f"{BASE_URL}/payments",
            json={"message": "Forbidden"},
            status=403,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))

        with pytest.raises(AuthorizationError) as exc_info:
            client.payments.list()

        assert exc_info.value.status == 403
        assert exc_info.value.code == "UNAUTHORIZED"

    @responses.activate
    def test_not_found_error(self):
        """Testa erro de recurso não encontrado (404)."""
        responses.add(
            responses.GET,
            f"{BASE_URL}/payments/invalid-uuid",
            json={"message": "Payment not found"},
            status=404,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))

        with pytest.raises(NotFoundError) as exc_info:
            client.payments.get("invalid-uuid")

        assert exc_info.value.status == 404
        assert exc_info.value.code == "NOT_FOUND"

    @responses.activate
    def test_validation_error(self):
        """Testa erro de validação (422)."""
        responses.add(
            responses.POST,
            f"{BASE_URL}/payments",
            json={
                "message": "Validation error",
                "errors": {"value": ["Value must be positive"]},
            },
            status=422,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))

        with pytest.raises(ValidationError) as exc_info:
            client.payments.create({"type": "pix", "value": -100})

        assert exc_info.value.status == 422
        assert exc_info.value.code == "VALIDATION_ERROR"

    @responses.activate
    def test_server_error(self):
        """Testa erro de servidor (500)."""
        responses.add(
            responses.GET,
            f"{BASE_URL}/payments",
            json={"message": "Internal server error"},
            status=500,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))

        with pytest.raises(ServerError) as exc_info:
            client.payments.list()

        assert exc_info.value.status == 500
        assert exc_info.value.code == "SERVER_ERROR"

    def test_plowf_error_str(self):
        """Testa representação string do PlowfError."""
        error = PlowfError("Test error", 400, "TEST_ERROR", {"field": "value"})

        assert str(error) == "TEST_ERROR: Test error"
        assert error.status == 400
        assert error.data == {"field": "value"}
