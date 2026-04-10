"""
Testes do recurso de chaves PIX do SDK Plowf.
"""

import responses

from plowf import (
    CreatePixKeyData,
    ListPixKeysParams,
    PlowfClient,
    PlowfConfig,
    RequestPixKeyAuthCodeData,
)
from plowf.config import BASE_URL


class TestPixKeysService:
    """Testes para o servico de chaves PIX."""

    @responses.activate
    def test_list_pix_keys(self):
        responses.add(
            responses.GET,
            f"{BASE_URL}/pix-keys",
            json={
                "data": [
                    {
                        "key": "user@email.com",
                        "type": "EMAIL",
                        "is_active": True,
                        "created_at": "2024-01-01T00:00:00Z",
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
        response = client.pix_keys.list(ListPixKeysParams(type="EMAIL", is_active=True))

        assert len(response.data) == 1
        assert response.data[0].key == "user@email.com"
        assert response.meta.total == 1

    @responses.activate
    def test_get_pix_key_encodes_path(self):
        responses.add(
            responses.GET,
            f"{BASE_URL}/pix-keys/%2B5511999999999",
            json={
                "message": "Chave PIX encontrada com sucesso.",
                "data": {
                    "key": "+5511999999999",
                    "type": "PHONE",
                    "is_active": True,
                    "created_at": "2024-01-01T00:00:00Z",
                },
            },
            status=200,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.pix_keys.get("+5511999999999")

        assert response.message == "Chave PIX encontrada com sucesso."
        assert response.data.key == "+5511999999999"

    @responses.activate
    def test_create_pix_key(self):
        responses.add(
            responses.POST,
            f"{BASE_URL}/pix-keys",
            json={
                "message": "Chave PIX criada com sucesso.",
                "data": {
                    "key": "550e8400-e29b-41d4-a716-446655440000",
                    "type": "RANDOM",
                    "is_active": True,
                    "created_at": "2024-01-01T00:00:00Z",
                },
            },
            status=201,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.pix_keys.create(CreatePixKeyData(type="RANDOM"))

        assert response.message == "Chave PIX criada com sucesso."
        assert response.data.type == "RANDOM"

    @responses.activate
    def test_delete_pix_key(self):
        responses.add(
            responses.DELETE,
            f"{BASE_URL}/pix-keys/user%40email.com",
            json={"message": "Chave PIX removida com sucesso."},
            status=200,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.pix_keys.delete("user@email.com")

        assert response.message == "Chave PIX removida com sucesso."

    @responses.activate
    def test_request_pix_key_auth_code(self):
        responses.add(
            responses.POST,
            f"{BASE_URL}/pix-keys/auth-code",
            json={
                "message": "Codigo de autenticacao enviado com sucesso.",
                "data": {
                    "auth_code_id": "abc123xyz",
                },
            },
            status=200,
        )

        client = PlowfClient(PlowfConfig(api_key="test_key"))
        response = client.pix_keys.request_auth_code(
            RequestPixKeyAuthCodeData(key="user@email.com")
        )

        assert response.message == "Codigo de autenticacao enviado com sucesso."
        assert response.data.auth_code_id == "abc123xyz"
