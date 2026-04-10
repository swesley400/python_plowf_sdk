"""
Serviço de MEDs (Mecanismo Especial de Devolução)
"""

from dataclasses import dataclass
from typing import Any, List, Optional, Union

from ..http.http_client import HttpClient
from ..types import (
    ApiResponse,
    PaginatedResponse,
    PaginationMeta,
    PaginationParams,
    Account,
)
from ..utils import to_query_string


# MED Types
MedStatus = str  # 'PENDING' | 'PROCESSING' | 'ACCEPTED' | 'REJECTED' | 'CANCELLED'
MedType = str  # 'RECEIVED_MED' | 'REQUESTED_MED'
DisputeType = str  # 'UNDEFINED' | 'SCAM' | 'WRONG_TRANSACTION' | 'COERCION_CRIME' | 'UNAUTHORIZED_ACCESS'


@dataclass
class MedAttachment:
    """Anexo do MED."""

    uuid: str
    url: str

    @classmethod
    def from_dict(cls, data: dict) -> "MedAttachment":
        return cls(uuid=data.get("uuid", ""), url=data.get("url", ""))


@dataclass
class PixInitiation:
    """Iniciação do PIX."""

    sender: Optional[Account]
    receiver: Optional[Account]
    txid: Optional[str]
    value: str
    type: str
    pix_key: Optional[str]
    additional_info: List[dict]
    status: str
    expires_at: Optional[str]
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "PixInitiation":
        sender = Account.from_dict(data["sender"]) if data.get("sender") else None
        receiver = Account.from_dict(data["receiver"]) if data.get("receiver") else None
        return cls(
            sender=sender,
            receiver=receiver,
            txid=data.get("txid"),
            value=str(data.get("value", "0")),
            type=data.get("type", ""),
            pix_key=data.get("pix_key"),
            additional_info=data.get("additional_info", []),
            status=data.get("status", ""),
            expires_at=data.get("expires_at"),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class PixTransaction:
    """Transação PIX."""

    uuid: str
    initiation: PixInitiation
    value: str
    movement_type: str
    type: str
    status: str
    end_to_end: Optional[str]
    settled_at: Optional[str]
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "PixTransaction":
        initiation = PixInitiation.from_dict(data.get("initiation", {}))
        return cls(
            uuid=data.get("uuid", ""),
            initiation=initiation,
            value=str(data.get("value", "0")),
            movement_type=data.get("movement_type", "IN"),
            type=data.get("type", ""),
            status=data.get("status", ""),
            end_to_end=data.get("end_to_end"),
            settled_at=data.get("settled_at"),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class Med:
    """MED (Mecanismo Especial de Devolução)."""

    uuid: str
    pix_in_transaction: PixTransaction
    attachments: List[MedAttachment]
    med_type: MedType
    dispute_type: DisputeType
    status: MedStatus
    details: Optional[str]
    analysis: Optional[str]
    resolved: bool
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "Med":
        pix_in_transaction = PixTransaction.from_dict(data.get("pix_in_transaction", {}))
        attachments = [MedAttachment.from_dict(a) for a in data.get("attachments", [])]
        return cls(
            uuid=data.get("uuid", ""),
            pix_in_transaction=pix_in_transaction,
            attachments=attachments,
            med_type=data.get("med_type", "RECEIVED_MED"),
            dispute_type=data.get("dispute_type", "UNDEFINED"),
            status=data.get("status", "PENDING"),
            details=data.get("details"),
            analysis=data.get("analysis"),
            resolved=data.get("resolved", False),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class ListMedsParams(PaginationParams):
    """Parâmetros para listar MEDs."""

    uuid: Optional[str] = None
    status: Optional[MedStatus] = None
    med_type: Optional[MedType] = None
    dispute_type: Optional[DisputeType] = None
    resolved: Optional[bool] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None

    def to_dict(self) -> dict:
        result = super().to_dict()
        if self.uuid is not None:
            result["uuid"] = self.uuid
        if self.status is not None:
            result["status"] = self.status
        if self.med_type is not None:
            result["med_type"] = self.med_type
        if self.dispute_type is not None:
            result["dispute_type"] = self.dispute_type
        if self.resolved is not None:
            result["resolved"] = self.resolved
        if self.start_date is not None:
            result["start_date"] = self.start_date
        if self.end_date is not None:
            result["end_date"] = self.end_date
        return result


@dataclass
class ReplyMedData:
    """Dados para responder um MED."""

    accept: bool
    analysis: str

    def to_dict(self) -> dict:
        return {"accept": self.accept, "analysis": self.analysis}


class MedsService:
    """Serviço para gerenciar MEDs (Mecanismo Especial de Devolução)."""

    def __init__(self, http: HttpClient):
        self._http = http
        self._base_path = "/meds"

    def list(
        self, params: Optional[Union[ListMedsParams, dict]] = None
    ) -> PaginatedResponse[Med]:
        """
        Lista MEDs com paginação e filtros.

        Args:
            params: Parâmetros de listagem

        Returns:
            PaginatedResponse com lista de MEDs e metadados de paginação
        """
        if params is None:
            query = ""
        elif isinstance(params, dict):
            query = to_query_string(params)
        else:
            query = to_query_string(params.to_dict())

        response = self._http.get(f"{self._base_path}{query}")

        meds = [Med.from_dict(item) for item in response.get("data", [])]
        meta = PaginationMeta.from_dict(response.get("meta", {}))

        return PaginatedResponse(data=meds, meta=meta)

    def get(self, uuid: str) -> ApiResponse[Med]:
        """
        Busca um MED pelo UUID.

        Args:
            uuid: UUID do MED

        Returns:
            ApiResponse com dados do MED
        """
        response = self._http.get(f"{self._base_path}/{uuid}")
        med = Med.from_dict(response.get("data", {}))
        return ApiResponse(data=med)

    def reply(
        self, uuid: str, data: Union[ReplyMedData, dict]
    ) -> ApiResponse[Med]:
        """
        Responde a um MED.

        Args:
            uuid: UUID do MED
            data: Dados da resposta (accept, analysis)

        Returns:
            ApiResponse com dados do MED atualizado
        """
        if isinstance(data, dict):
            payload = data
        else:
            payload = data.to_dict()

        response = self._http.post(f"{self._base_path}/{uuid}/reply", payload)
        med = Med.from_dict(response.get("data", {}))
        return ApiResponse(data=med)
