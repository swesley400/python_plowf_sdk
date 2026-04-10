"""
Serviço de Transferências (Transfers)
"""

from typing import Optional, Union

from ..http.http_client import HttpClient
from ..types import (
    ApiResponse,
    CreateTransferData,
    ListTransfersParams,
    PaginatedResponse,
    PaginationMeta,
    Transfer,
)
from ..utils import to_query_string


class TransfersService:
    """Serviço para gerenciar transferências PIX."""

    def __init__(self, http: HttpClient):
        self._http = http
        self._base_path = "/transfers"

    def list(
        self, params: Optional[Union[ListTransfersParams, dict]] = None
    ) -> PaginatedResponse[Transfer]:
        """
        Lista transferências com paginação e filtros.

        Args:
            params: Parâmetros de listagem (page, per_page, status, type)

        Returns:
            PaginatedResponse com lista de transferências e metadados de paginação
        """
        if params is None:
            query = ""
        elif isinstance(params, dict):
            query = to_query_string(params)
        else:
            query = to_query_string(params.to_dict())

        response = self._http.get(f"{self._base_path}{query}")

        transfers = [Transfer.from_dict(item) for item in response.get("data", [])]
        meta = PaginationMeta.from_dict(response.get("meta", {}))

        return PaginatedResponse(data=transfers, meta=meta)

    def get(self, uuid: str) -> ApiResponse[Transfer]:
        """
        Busca uma transferência pelo UUID.

        Args:
            uuid: UUID da transferência

        Returns:
            ApiResponse com dados da transferência
        """
        response = self._http.get(f"{self._base_path}/{uuid}")
        transfer = Transfer.from_dict(response.get("data", {}))
        return ApiResponse(data=transfer)

    def create(self, data: Union[CreateTransferData, dict]) -> ApiResponse[Transfer]:
        """
        Cria uma nova transferência PIX.

        Args:
            data: Dados da transferência (value, pix_key, account_uuid, external_ref, final_beneficiary)

        Returns:
            ApiResponse com dados da transferência criada
        """
        if isinstance(data, dict):
            payload = data
        else:
            payload = data.to_dict()

        response = self._http.post(self._base_path, payload)
        transfer = Transfer.from_dict(response.get("data", {}))
        return ApiResponse(data=transfer)
