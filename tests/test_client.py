"""
Testes do cliente Plowf
"""

import pytest
import responses

from plowf import PlowfClient, PlowfConfig
from plowf.config import BASE_URL


class TestPlowfClient:
    """Testes para o PlowfClient."""

    def test_client_initialization(self):
        """Testa inicialização do cliente."""
        config = PlowfConfig(api_key="test_api_key")
        client = PlowfClient(config)

        assert client.payments is not None
        assert client.transfers is not None
        assert client.webhooks is not None
        assert client.pix_keys is not None

    def test_client_with_custom_config(self):
        """Testa inicialização com configuração customizada."""
        config = PlowfConfig(
            api_key="test_api_key",
            timeout=60,
            retries=5,
            verify_ssl=False,
        )
        client = PlowfClient(config)

        assert client._config["timeout"] == 60
        assert client._config["retries"] == 5
        assert client._config["verify_ssl"] is False


class TestPaymentsService:
    """Testes para o serviço de pagamentos."""

    @responses.activate
    def test_list_payments(self):
        """Testa listagem de cobranças."""
        responses.add(
            responses.GET,
            f"{BASE_URL}/payments",
            json={
                "data": [
                    {
                        "uuid": "test-uuid",
                        "value": 1000,
                        "total_value": 1000,
                        "fees": 0,
                        "currency": "BRL",
                        "status": "PENDING",
                        "type": "PIX",
                        "payment": None,
                        "external_ref": None,
                        "final_beneficiary": None,
                        "history": [],
                        "created_at": "2024-01-01T00:00:00Z",
                        "updated_at": "2024-01-01T00:00:00Z",
                    }
                ],
                "meta": {
                    "current_page": 1,
                    "from": 1,
                    "last_page": 1,
                    "per_page": 20,
                    "to": 1,
                    "total": 1,
                },
            },
            status=200,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.payments.list()

        assert len(response.data) == 1
        assert response.data[0].uuid == "test-uuid"
        assert response.meta.total == 1

    @responses.activate
    def test_create_payment(self):
        """Testa criação de cobrança."""
        responses.add(
            responses.POST,
            f"{BASE_URL}/payments",
            json={
                "data": {
                    "uuid": "new-uuid",
                    "value": 1500,
                    "total_value": 1500,
                    "fees": 0,
                    "currency": "BRL",
                    "status": "PENDING",
                    "type": "PIX",
                    "payment": {
                        "uuid": "payment-uuid",
                        "value": 1500,
                        "type": "PIX",
                        "status": "PENDING",
                        "payload": "00020126...",
                        "pix": None,
                        "expires_at": "2024-01-02T00:00:00Z",
                        "created_at": "2024-01-01T00:00:00Z",
                        "updated_at": "2024-01-01T00:00:00Z",
                    },
                    "external_ref": "PEDIDO-123",
                    "final_beneficiary": None,
                    "history": [],
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-01T00:00:00Z",
                }
            },
            status=201,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.payments.create({
            "type": "pix",
            "value": 1500,
            "external_ref": "PEDIDO-123",
        })

        assert response.data.uuid == "new-uuid"
        assert response.data.value == 1500
        assert response.data.payment.payload == "00020126..."


class TestTransfersService:
    """Testes para o serviço de transferências."""

    @responses.activate
    def test_create_transfer(self):
        """Testa criação de transferência."""
        responses.add(
            responses.POST,
            f"{BASE_URL}/transfers",
            json={
                "data": {
                    "uuid": "transfer-uuid",
                    "value": 5000,
                    "fees": 0,
                    "currency": "BRL",
                    "status": "PENDING",
                    "type": "PIX",
                    "pix_key": "email@test.com",
                    "pix_holder_document": "12345678900",
                    "external_ref": "TRANSF-001",
                    "final_beneficiary": None,
                    "transfer": None,
                    "history": [],
                    "created_at": "2024-01-01T00:00:00Z",
                }
            },
            status=201,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.transfers.create({
            "value": 5000,
            "pix_key": "email@test.com",
            "external_ref": "TRANSF-001",
        })

        assert response.data.uuid == "transfer-uuid"
        assert response.data.value == 5000
        assert response.data.pix_key == "email@test.com"


class TestWebhooksService:
    """Testes para o serviço de webhooks."""

    @responses.activate
    def test_create_webhook(self):
        """Testa criação de webhook."""
        responses.add(
            responses.POST,
            f"{BASE_URL}/webhooks",
            json={
                "data": {
                    "uuid": "webhook-uuid",
                    "url": "https://example.com/webhook",
                    "token": "secret_token",
                    "status": "ACTIVE",
                    "created_at": "2024-01-01T00:00:00Z",
                }
            },
            status=201,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.webhooks.create({
            "url": "https://example.com/webhook",
            "token": "secret_token",
        })

        assert response.data.uuid == "webhook-uuid"
        assert response.data.url == "https://example.com/webhook"
        assert response.data.status == "ACTIVE"

    @responses.activate
    def test_delete_webhook(self):
        """Testa exclusão de webhook."""
        responses.add(
            responses.DELETE,
            f"{BASE_URL}/webhooks/webhook-uuid",
            json={"message": "Webhook deleted successfully"},
            status=200,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.webhooks.delete("webhook-uuid")

        assert response.message == "Webhook deleted successfully"
