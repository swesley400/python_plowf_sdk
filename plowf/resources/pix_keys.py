"""
Servico de chaves PIX.
"""

from dataclasses import dataclass
from typing import Optional, Union
from urllib.parse import quote

from ..http.http_client import HttpClient
from ..types import ApiResponse, PaginatedResponse, PaginationMeta, PaginationParams
from ..utils import to_query_string

PixKeyType = str  # 'DOCUMENT' | 'EMAIL' | 'PHONE' | 'RANDOM'


@dataclass
class PixKey:
    """Chave PIX cadastrada."""

    key: str
    type: PixKeyType
    is_active: bool
    created_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "PixKey":
        return cls(
            key=data.get("key", ""),
            type=data.get("type", "DOCUMENT"),
            is_active=data.get("is_active", False),
            created_at=data.get("created_at", ""),
        )


@dataclass
class PixKeyAuthCode:
    """Resposta de codigo de autenticacao."""

    auth_code_id: str

    @classmethod
    def from_dict(cls, data: dict) -> "PixKeyAuthCode":
        return cls(auth_code_id=data.get("auth_code_id", ""))


@dataclass
class RequestPixKeyAuthCodeData:
    """Dados para solicitar codigo de autenticacao."""

    key: str

    def to_dict(self) -> dict:
        return {"key": self.key}


@dataclass
class CreatePixKeyData:
    """Dados para criar uma chave PIX."""

    type: PixKeyType
    auth_code_id: Optional[str] = None
    auth_code: Optional[str] = None

    def to_dict(self) -> dict:
        result = {"type": self.type}
        if self.auth_code_id is not None:
            result["auth_code_id"] = self.auth_code_id
        if self.auth_code is not None:
            result["auth_code"] = self.auth_code
        return result


@dataclass
class ListPixKeysParams(PaginationParams):
    """Parametros para listar chaves PIX."""

    type: Optional[PixKeyType] = None
    is_active: Optional[bool] = None

    def to_dict(self) -> dict:
        result = super().to_dict()
        if self.type is not None:
            result["type"] = self.type
        if self.is_active is not None:
            result["is_active"] = self.is_active
        return result


@dataclass
class MessageResponse:
    """Resposta simples com mensagem."""

    message: str

    @classmethod
    def from_dict(cls, data: dict) -> "MessageResponse":
        return cls(message=data.get("message", ""))


class PixKeysService:
    """Servico para gerenciar chaves PIX."""

    def __init__(self, http: HttpClient):
        self._http = http
        self._base_path = "/pix-keys"

    def list(
        self, params: Optional[Union[ListPixKeysParams, dict]] = None
    ) -> PaginatedResponse[PixKey]:
        if params is None:
            query = ""
        elif isinstance(params, dict):
            query = to_query_string(params)
        else:
            query = to_query_string(params.to_dict())

        response = self._http.get(f"{self._base_path}{query}")
        keys = [PixKey.from_dict(item) for item in response.get("data", [])]
        meta = PaginationMeta.from_dict(response.get("meta", {}))
        return PaginatedResponse(data=keys, meta=meta)

    def get(self, key: str) -> ApiResponse[PixKey]:
        response = self._http.get(f"{self._base_path}/{quote(key, safe='')}")
        return ApiResponse(
            data=PixKey.from_dict(response.get("data", {})),
            message=response.get("message"),
        )

    def create(self, data: Union[CreatePixKeyData, dict]) -> ApiResponse[PixKey]:
        payload = data if isinstance(data, dict) else data.to_dict()
        response = self._http.post(self._base_path, payload)
        return ApiResponse(
            data=PixKey.from_dict(response.get("data", {})),
            message=response.get("message"),
        )

    def delete(self, key: str) -> MessageResponse:
        response = self._http.delete(f"{self._base_path}/{quote(key, safe='')}")
        return MessageResponse.from_dict(response)

    def request_auth_code(
        self, data: Union[RequestPixKeyAuthCodeData, dict]
    ) -> ApiResponse[PixKeyAuthCode]:
        payload = data if isinstance(data, dict) else data.to_dict()
        response = self._http.post(f"{self._base_path}/auth-code", payload)
        return ApiResponse(
            data=PixKeyAuthCode.from_dict(response.get("data", {})),
            message=response.get("message"),
        )
