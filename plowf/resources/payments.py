"""
Serviço de Cobranças (Payments)
"""

from typing import Optional, Union

from ..http.http_client import HttpClient
from ..types import (
    ApiResponse,
    Charge,
    CreateChargeData,
    ListChargesParams,
    PaginatedResponse,
    PaginationMeta,
    RefundChargeData,
    RefundResponse,
)
from ..utils import to_query_string


class PaymentsService:
    """Serviço para gerenciar cobranças PIX."""

    def __init__(self, http: HttpClient):
        self._http = http
        self._base_path = "/payments"

    def list(
        self, params: Optional[Union[ListChargesParams, dict]] = None
    ) -> PaginatedResponse[Charge]:
        """
        Lista cobranças com paginação e filtros.

        Args:
            params: Parâmetros de listagem (page, per_page, status, type)

        Returns:
            PaginatedResponse com lista de cobranças e metadados de paginação
        """
        if params is None:
            query = ""
        elif isinstance(params, dict):
            query = to_query_string(params)
        else:
            query = to_query_string(params.to_dict())

        response = self._http.get(f"{self._base_path}{query}")

        charges = [Charge.from_dict(item) for item in response.get("data", [])]
        meta = PaginationMeta.from_dict(response.get("meta", {}))

        return PaginatedResponse(data=charges, meta=meta)

    def get(self, uuid: str) -> ApiResponse[Charge]:
        """
        Busca uma cobrança pelo UUID.

        Args:
            uuid: UUID da cobrança

        Returns:
            ApiResponse com dados da cobrança
        """
        response = self._http.get(f"{self._base_path}/{uuid}")
        charge = Charge.from_dict(response.get("data", {}))
        return ApiResponse(data=charge)

    def create(self, data: Union[CreateChargeData, dict]) -> ApiResponse[Charge]:
        """
        Cria uma nova cobrança PIX.

        Args:
            data: Dados da cobrança (type, value, external_ref, final_beneficiary)

        Returns:
            ApiResponse com dados da cobrança criada
        """
        if isinstance(data, dict):
            payload = data
        else:
            payload = data.to_dict()

        response = self._http.post(self._base_path, payload)
        charge = Charge.from_dict(response.get("data", {}))
        return ApiResponse(data=charge)

    def refund(
        self, uuid: str, data: Optional[Union[RefundChargeData, dict]] = None
    ) -> ApiResponse[RefundResponse]:
        """
        Estorna uma cobrança (total ou parcial).

        Args:
            uuid: UUID da cobrança
            data: Dados do estorno (value para estorno parcial)

        Returns:
            ApiResponse com dados do estorno
        """
        if data is None:
            payload = None
        elif isinstance(data, dict):
            payload = data
        else:
            payload = data.to_dict()

        response = self._http.post(f"{self._base_path}/{uuid}/refund", payload)
        refund = RefundResponse.from_dict(response.get("data", {}))
        return ApiResponse(data=refund)
