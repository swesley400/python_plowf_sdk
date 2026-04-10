"""
Tipos e interfaces do SDK Plowf
"""

from dataclasses import dataclass, field
from typing import Any, Generic, List, Literal, Optional, TypeVar, Union


def _to_int(value: Any, default: int = 0) -> int:
    """Converte valor para int, tratando strings."""
    if value is None:
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

# Type aliases
ChargeStatus = Literal[
    "UNDEFINED",
    "PENDING",
    "PAID",
    "FAILED",
    "REFUNDED",
    "PARTIALLY_REFUNDED",
    "CANCELLED",
    "EXPIRED",
    "PROCESSING",
]

ChargeType = Literal["UNDEFINED", "PIX"]

TransferStatus = Literal[
    "UNDEFINED",
    "PENDING",
    "PAID",
    "FAILED",
    "REFUNDED",
    "PARTIALLY_REFUNDED",
    "CANCELLED",
    "EXPIRED",
    "PROCESSING",
]

TransferType = Literal["UNDEFINED", "PIX"]

WebhookStatus = Literal["ACTIVE", "INACTIVE"]

AccountType = Literal["CHECKING", "SAVINGS"]

PixType = Literal["QR_DYNAMIC", "QR_STATIC"]

MovementType = Literal["IN", "OUT"]

SplitType = Literal["PERCENTAGE", "FIXED"]

SplitStatus = Literal["PENDING", "CREDITED", "FAILED"]


# Common types
@dataclass
class PaginationMeta:
    """Metadados de paginação."""

    current_page: int
    from_: int
    last_page: int
    per_page: int
    to: int
    total: int

    @classmethod
    def from_dict(cls, data: dict) -> "PaginationMeta":
        return cls(
            current_page=data.get("current_page", 0),
            from_=data.get("from", 0),
            last_page=data.get("last_page", 0),
            per_page=data.get("per_page", 0),
            to=data.get("to", 0),
            total=data.get("total", 0),
        )


@dataclass
class PaginationParams:
    """Parâmetros de paginação."""

    page: Optional[int] = None
    per_page: Optional[int] = None

    def to_dict(self) -> dict:
        result = {}
        if self.page is not None:
            result["page"] = self.page
        if self.per_page is not None:
            result["per_page"] = self.per_page
        return result


@dataclass
class Bank:
    """Informações do banco."""

    code: str
    name: str

    @classmethod
    def from_dict(cls, data: dict) -> "Bank":
        return cls(code=data.get("code", ""), name=data.get("name", ""))


@dataclass
class Account:
    """Informações da conta."""

    name: str
    document: str
    account_number: str
    account_agency: str
    bank: Bank
    account_type: AccountType

    @classmethod
    def from_dict(cls, data: dict) -> "Account":
        return cls(
            name=data.get("name", ""),
            document=data.get("document", ""),
            account_number=data.get("account_number", ""),
            account_agency=data.get("account_agency", ""),
            bank=Bank.from_dict(data.get("bank", {})),
            account_type=data.get("account_type", "CHECKING"),
        )


@dataclass
class FinalBeneficiary:
    """Beneficiário final."""

    name: str
    document: str

    @classmethod
    def from_dict(cls, data: dict) -> "FinalBeneficiary":
        return cls(name=data.get("name", ""), document=data.get("document", ""))

    def to_dict(self) -> dict:
        return {"name": self.name, "document": self.document}


@dataclass
class StatusHistory:
    """Histórico de status."""

    status: str
    created_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "StatusHistory":
        return cls(status=data.get("status", ""), created_at=data.get("created_at", ""))


@dataclass
class AdditionalInfo:
    """Informações adicionais."""

    name: str
    value: str

    @classmethod
    def from_dict(cls, data: dict) -> "AdditionalInfo":
        return cls(name=data.get("name", ""), value=data.get("value", ""))


# Response types
T = TypeVar("T")


@dataclass
class ApiResponse(Generic[T]):
    """Resposta da API."""

    data: T
    message: Optional[str] = None


@dataclass
class PaginatedResponse(Generic[T]):
    """Resposta paginada da API."""

    data: List[T]
    meta: PaginationMeta


# Payment types
@dataclass
class PixDetails:
    """Detalhes do PIX."""

    sender: Optional[Account]
    receiver: Optional[Account]
    txid: str
    value: int
    type: PixType
    additional_info: List[AdditionalInfo]
    transaction: Optional[Any]
    status: str
    expires_at: str
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "PixDetails":
        sender = Account.from_dict(data["sender"]) if data.get("sender") else None
        receiver = Account.from_dict(data["receiver"]) if data.get("receiver") else None
        additional_info = [
            AdditionalInfo.from_dict(info)
            for info in data.get("additional_info", [])
        ]
        return cls(
            sender=sender,
            receiver=receiver,
            txid=data.get("txid", ""),
            value=_to_int(data.get("value"), 0),
            type=data.get("type", "QR_DYNAMIC"),
            additional_info=additional_info,
            transaction=data.get("transaction"),
            status=data.get("status", ""),
            expires_at=data.get("expires_at", ""),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class PaymentDetails:
    """Detalhes do pagamento."""

    uuid: str
    value: int
    type: ChargeType
    status: str
    payload: str
    pix: Optional[PixDetails]
    expires_at: str
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "PaymentDetails":
        pix = PixDetails.from_dict(data["pix"]) if data.get("pix") else None
        return cls(
            uuid=data.get("uuid", ""),
            value=_to_int(data.get("value"), 0),
            type=data.get("type", "UNDEFINED"),
            status=data.get("status", ""),
            payload=data.get("payload", ""),
            pix=pix,
            expires_at=data.get("expires_at", ""),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class SplitRecipientAccount:
    """Conta destinatária do split."""

    uuid: str
    name: str

    @classmethod
    def from_dict(cls, data: dict) -> "SplitRecipientAccount":
        return cls(uuid=data.get("uuid", ""), name=data.get("name", ""))


@dataclass
class Split:
    """Split de pagamento."""

    uuid: str
    type: SplitType
    value: int
    status: SplitStatus
    recipient_account: SplitRecipientAccount

    @classmethod
    def from_dict(cls, data: dict) -> "Split":
        recipient_account = SplitRecipientAccount.from_dict(
            data.get("recipient_account", {})
        )
        return cls(
            uuid=data.get("uuid", ""),
            type=data.get("type", "PERCENTAGE"),
            value=_to_int(data.get("value"), 0),
            status=data.get("status", "PENDING"),
            recipient_account=recipient_account,
        )


@dataclass
class CreateSplitData:
    """Dados para criar um split."""

    type: Literal["percentage", "fixed"]
    value: int
    recipient_account_uuid: str

    def to_dict(self) -> dict:
        return {
            "type": self.type,
            "value": self.value,
            "recipient_account_uuid": self.recipient_account_uuid,
        }


@dataclass
class Charge:
    """Cobrança."""

    uuid: str
    value: int
    total_value: int
    fees: int
    currency: str
    status: ChargeStatus
    type: ChargeType
    payment: Optional[PaymentDetails]
    external_ref: Optional[str]
    final_beneficiary: Optional[FinalBeneficiary]
    splits: List[Split]
    history: List[StatusHistory]
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "Charge":
        payment = (
            PaymentDetails.from_dict(data["payment"]) if data.get("payment") else None
        )
        final_beneficiary = (
            FinalBeneficiary.from_dict(data["final_beneficiary"])
            if data.get("final_beneficiary")
            else None
        )
        splits = [Split.from_dict(s) for s in data.get("splits", [])]
        history = [StatusHistory.from_dict(h) for h in data.get("history", [])]
        return cls(
            uuid=data.get("uuid", ""),
            value=_to_int(data.get("value"), 0),
            total_value=_to_int(data.get("total_value"), 0),
            fees=_to_int(data.get("fees"), 0),
            currency=data.get("currency", "BRL"),
            status=data.get("status", "UNDEFINED"),
            type=data.get("type", "UNDEFINED"),
            payment=payment,
            external_ref=data.get("external_ref"),
            final_beneficiary=final_beneficiary,
            splits=splits,
            history=history,
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class CreateChargeData:
    """Dados para criar uma cobrança."""

    type: Literal["pix"]
    value: int
    external_ref: Optional[str] = None
    final_beneficiary: Optional[FinalBeneficiary] = None
    splits: Optional[List[CreateSplitData]] = None

    def to_dict(self) -> dict:
        result: dict = {"type": self.type, "value": self.value}
        if self.external_ref is not None:
            result["external_ref"] = self.external_ref
        if self.final_beneficiary is not None:
            result["final_beneficiary"] = self.final_beneficiary.to_dict()
        if self.splits is not None:
            result["splits"] = [s.to_dict() for s in self.splits]
        return result


@dataclass
class RefundChargeData:
    """Dados para estornar uma cobrança."""

    value: Optional[int] = None

    def to_dict(self) -> dict:
        result = {}
        if self.value is not None:
            result["value"] = self.value
        return result


@dataclass
class RefundResponse:
    """Resposta de estorno."""

    uuid: str
    status: str
    value: int
    fees: int
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "RefundResponse":
        return cls(
            uuid=data.get("uuid", ""),
            status=data.get("status", ""),
            value=_to_int(data.get("value"), 0),
            fees=_to_int(data.get("fees"), 0),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class ListChargesParams(PaginationParams):
    """Parâmetros para listar cobranças."""

    uuid: Optional[str] = None
    status: Optional[ChargeStatus] = None
    type: Optional[ChargeType] = None
    end_to_end: Optional[str] = None
    charge_start_date: Optional[str] = None
    charge_end_date: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None

    def to_dict(self) -> dict:
        result = super().to_dict()
        if self.uuid is not None:
            result["uuid"] = self.uuid
        if self.status is not None:
            result["status"] = self.status
        if self.type is not None:
            result["type"] = self.type
        if self.end_to_end is not None:
            result["end_to_end"] = self.end_to_end
        if self.charge_start_date is not None:
            result["charge_start_date"] = self.charge_start_date
        if self.charge_end_date is not None:
            result["charge_end_date"] = self.charge_end_date
        if self.start_date is not None:
            result["start_date"] = self.start_date
        if self.end_date is not None:
            result["end_date"] = self.end_date
        return result


# Transfer types
@dataclass
class TransferDetails:
    """Detalhes da transferência."""

    uuid: str
    value: int
    movement_type: MovementType
    type: TransferType
    status: str
    end_to_end: Optional[str]
    error: Optional[str]
    settled_at: Optional[str]
    created_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "TransferDetails":
        return cls(
            uuid=data.get("uuid", ""),
            value=_to_int(data.get("value"), 0),
            movement_type=data.get("movement_type", "OUT"),
            type=data.get("type", "UNDEFINED"),
            status=data.get("status", ""),
            end_to_end=data.get("end_to_end"),
            error=data.get("error"),
            settled_at=data.get("settled_at"),
            created_at=data.get("created_at", ""),
        )


@dataclass
class Transfer:
    """Transferência."""

    uuid: str
    value: int
    fees: int
    currency: str
    status: TransferStatus
    type: TransferType
    pix_key: str
    pix_holder_document: str
    external_ref: Optional[str]
    final_beneficiary: Optional[FinalBeneficiary]
    transfer: Optional[TransferDetails]
    history: List[StatusHistory]
    created_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "Transfer":
        final_beneficiary = (
            FinalBeneficiary.from_dict(data["final_beneficiary"])
            if data.get("final_beneficiary")
            else None
        )
        transfer = (
            TransferDetails.from_dict(data["transfer"])
            if data.get("transfer")
            else None
        )
        history = [StatusHistory.from_dict(h) for h in data.get("history", [])]
        return cls(
            uuid=data.get("uuid", ""),
            value=_to_int(data.get("value"), 0),
            fees=_to_int(data.get("fees"), 0),
            currency=data.get("currency", "BRL"),
            status=data.get("status", "UNDEFINED"),
            type=data.get("type", "UNDEFINED"),
            pix_key=data.get("pix_key", ""),
            pix_holder_document=data.get("pix_holder_document", ""),
            external_ref=data.get("external_ref"),
            final_beneficiary=final_beneficiary,
            transfer=transfer,
            history=history,
            created_at=data.get("created_at", ""),
        )


@dataclass
class CreateTransferData:
    """Dados para criar uma transferência."""

    value: int
    pix_key: str
    document: Optional[str] = None
    account_uuid: Optional[str] = None
    external_ref: Optional[str] = None
    final_beneficiary: Optional[FinalBeneficiary] = None

    def to_dict(self) -> dict:
        result: dict = {"value": self.value, "pix_key": self.pix_key}
        if self.document is not None:
            result["document"] = self.document
        if self.account_uuid is not None:
            result["account_uuid"] = self.account_uuid
        if self.external_ref is not None:
            result["external_ref"] = self.external_ref
        if self.final_beneficiary is not None:
            result["final_beneficiary"] = self.final_beneficiary.to_dict()
        return result


@dataclass
class ListTransfersParams(PaginationParams):
    """Parâmetros para listar transferências."""

    uuid: Optional[str] = None
    status: Optional[TransferStatus] = None
    type: Optional[TransferType] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    transfer_start_date: Optional[str] = None
    transfer_end_date: Optional[str] = None

    def to_dict(self) -> dict:
        result = super().to_dict()
        if self.uuid is not None:
            result["uuid"] = self.uuid
        if self.status is not None:
            result["status"] = self.status
        if self.type is not None:
            result["type"] = self.type
        if self.start_date is not None:
            result["start_date"] = self.start_date
        if self.end_date is not None:
            result["end_date"] = self.end_date
        if self.transfer_start_date is not None:
            result["transfer_start_date"] = self.transfer_start_date
        if self.transfer_end_date is not None:
            result["transfer_end_date"] = self.transfer_end_date
        return result


# Webhook types
@dataclass
class Webhook:
    """Webhook."""

    uuid: str
    url: str
    token: str
    status: WebhookStatus
    created_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "Webhook":
        return cls(
            uuid=data.get("uuid", ""),
            url=data.get("url", ""),
            token=data.get("token", ""),
            status=data.get("status", "ACTIVE"),
            created_at=data.get("created_at", ""),
        )


@dataclass
class CreateWebhookData:
    """Dados para criar um webhook."""

    url: str
    token: Optional[str] = None

    def to_dict(self) -> dict:
        result: dict = {"url": self.url}
        if self.token is not None:
            result["token"] = self.token
        return result


@dataclass
class ListWebhooksParams(PaginationParams):
    """Parâmetros para listar webhooks."""

    status: Optional[WebhookStatus] = None

    def to_dict(self) -> dict:
        result = super().to_dict()
        if self.status is not None:
            result["status"] = self.status
        return result


@dataclass
class DeleteWebhookResponse:
    """Resposta de exclusão de webhook."""

    message: str

    @classmethod
    def from_dict(cls, data: dict) -> "DeleteWebhookResponse":
        return cls(message=data.get("message", ""))
