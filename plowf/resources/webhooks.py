"""
Serviço de Webhooks
"""

from typing import Optional, Union

from ..http.http_client import HttpClient
from ..types import (
    ApiResponse,
    CreateWebhookData,
    DeleteWebhookResponse,
    ListWebhooksParams,
    PaginatedResponse,
    PaginationMeta,
    Webhook,
)
from ..utils import to_query_string


class WebhooksService:
    """Serviço para gerenciar webhooks."""

    def __init__(self, http: HttpClient):
        self._http = http
        self._base_path = "/webhooks"

    def list(
        self, params: Optional[Union[ListWebhooksParams, dict]] = None
    ) -> PaginatedResponse[Webhook]:
        """
        Lista webhooks com paginação e filtros.

        Args:
            params: Parâmetros de listagem (page, per_page, status)

        Returns:
            PaginatedResponse com lista de webhooks e metadados de paginação
        """
        if params is None:
            query = ""
        elif isinstance(params, dict):
            query = to_query_string(params)
        else:
            query = to_query_string(params.to_dict())

        response = self._http.get(f"{self._base_path}{query}")

        webhooks = [Webhook.from_dict(item) for item in response.get("data", [])]
        meta = PaginationMeta.from_dict(response.get("meta", {}))

        return PaginatedResponse(data=webhooks, meta=meta)

    def get(self, uuid: str) -> ApiResponse[Webhook]:
        """
        Busca um webhook pelo UUID.

        Args:
            uuid: UUID do webhook

        Returns:
            ApiResponse com dados do webhook
        """
        response = self._http.get(f"{self._base_path}/{uuid}")
        webhook = Webhook.from_dict(response.get("data", {}))
        return ApiResponse(data=webhook)

    def create(self, data: Union[CreateWebhookData, dict]) -> ApiResponse[Webhook]:
        """
        Cria um novo webhook.

        Args:
            data: Dados do webhook (url, token)

        Returns:
            ApiResponse com dados do webhook criado
        """
        if isinstance(data, dict):
            payload = data
        else:
            payload = data.to_dict()

        response = self._http.post(self._base_path, payload)
        webhook = Webhook.from_dict(response.get("data", {}))
        return ApiResponse(data=webhook)

    def delete(self, uuid: str) -> DeleteWebhookResponse:
        """
        Remove um webhook.

        Args:
            uuid: UUID do webhook

        Returns:
            DeleteWebhookResponse com mensagem de confirmação
        """
        response = self._http.delete(f"{self._base_path}/{uuid}")
        return DeleteWebhookResponse.from_dict(response)
