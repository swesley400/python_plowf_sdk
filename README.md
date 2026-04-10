# plowf-sdk

SDK oficial Python para integração com a API do Plowf - Cobranças PIX, Transferências e Webhooks.

[![PyPI version](https://badge.fury.io/py/plowf-sdk.svg)](https://pypi.org/project/plowf-sdk/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)

## Índice

- [Instalação](#instalação)
- [Quick Start](#quick-start)
- [Configuração](#configuração)
- [Recursos](#recursos)
  - [Cobranças (Payments)](#cobranças-payments)
  - [Transferências (Transfers)](#transferências-transfers)
  - [Webhooks](#webhooks)
- [Tipos e Classes](#tipos-e-classes)
- [Tratamento de Erros](#tratamento-de-erros)
- [Exemplos Completos](#exemplos-completos)

---

## Instalação

```bash
pip install plowf-sdk
```

**Requisitos:** Python >= 3.8

---

## Quick Start

```python
from plowf import PlowfClient, PlowfConfig

client = PlowfClient(PlowfConfig(api_key="sua_api_key"))

# Criar uma cobrança PIX
charge = client.payments.create({
    "type": "pix",
    "value": 1500,  # R$ 15,00 em centavos
})

print("PIX Copia e Cola:", charge.data.payment.payload)
```

---

## Configuração

### PlowfConfig

| Propriedade | Tipo | Obrigatório | Padrão | Descrição |
|-------------|------|-------------|--------|-----------|
| `api_key` | `str` | ✅ | - | Sua chave de API do Plowf |
| `timeout` | `int` | ❌ | `30` | Timeout das requisições em segundos |
| `retries` | `int` | ❌ | `3` | Número de tentativas em caso de falha |
| `verify_ssl` | `bool` | ❌ | `True` | Verificação SSL (use `False` apenas em dev) |

```python
from plowf import PlowfClient, PlowfConfig

client = PlowfClient(PlowfConfig(
    api_key="ak_sua_chave_aqui",
    timeout=60,
    retries=5,
    verify_ssl=True,  # False apenas para desenvolvimento local
))
```

---

## Recursos

### Cobranças (Payments)

Gerencie cobranças PIX (recebimentos).

#### Métodos Disponíveis

| Método | Descrição |
|--------|-----------|
| `list(params?)` | Lista cobranças com paginação e filtros |
| `get(uuid)` | Busca uma cobrança pelo UUID |
| `create(data)` | Cria uma nova cobrança PIX |
| `refund(uuid, data?)` | Estorna uma cobrança (total ou parcial) |

#### Listar Cobranças

```python
response = client.payments.list({
    "page": 1,
    "per_page": 20,
    "status": "PAID",
    "type": "PIX",
})

print("Total:", response.meta.total)
print("Cobranças:", response.data)
```

#### Criar Cobrança

```python
from plowf import CreateChargeData, FinalBeneficiary

charge = client.payments.create(CreateChargeData(
    type="pix",
    value=10000,  # R$ 100,00 em centavos
    external_ref="PEDIDO-12345",
    final_beneficiary=FinalBeneficiary(
        name="João da Silva",
        document="12345678900",
    ),
))

# Dados do PIX gerado
print("UUID:", charge.data.uuid)
print("Status:", charge.data.status)
print("PIX Copia e Cola:", charge.data.payment.payload)
```

Ou usando dicionário:

```python
charge = client.payments.create({
    "type": "pix",
    "value": 10000,
    "external_ref": "PEDIDO-12345",
    "final_beneficiary": {
        "name": "João da Silva",
        "document": "12345678900",
    },
})
```

#### Buscar Cobrança

```python
charge = client.payments.get("770e8400-e29b-41d4-a716-446655440000")
print("Status:", charge.data.status)
```

#### Estornar Cobrança

```python
# Estorno total
client.payments.refund("770e8400-e29b-41d4-a716-446655440000")

# Estorno parcial
client.payments.refund("770e8400-e29b-41d4-a716-446655440000", {
    "value": 5000,  # R$ 50,00
})
```

---

### Transferências (Transfers)

Gerencie transferências PIX (envios).

#### Métodos Disponíveis

| Método | Descrição |
|--------|-----------|
| `list(params?)` | Lista transferências com paginação e filtros |
| `get(uuid)` | Busca uma transferência pelo UUID |
| `create(data)` | Cria uma nova transferência PIX |

#### Listar Transferências

```python
response = client.transfers.list({
    "page": 1,
    "per_page": 20,
    "status": "PAID",
})

print("Total:", response.meta.total)
```

#### Criar Transferência

```python
from plowf import CreateTransferData, FinalBeneficiary

transfer = client.transfers.create(CreateTransferData(
    value=5000,  # R$ 50,00 em centavos
    pix_key="email@exemplo.com",
    account_uuid="785f6c70-1402-4d49-9ff3-8224b16aa497",  # opcional
    external_ref="TRANSF-001",
    final_beneficiary=FinalBeneficiary(
        name="Maria Santos",
        document="98765432100",
    ),
))

print("UUID:", transfer.data.uuid)
print("Status:", transfer.data.status)
```

Ou usando dicionário:

```python
transfer = client.transfers.create({
    "value": 5000,
    "pix_key": "email@exemplo.com",
    "external_ref": "TRANSF-001",
})
```

#### Buscar Transferência

```python
transfer = client.transfers.get("550e8400-e29b-41d4-a716-446655440000")
print("End-to-End:", transfer.data.transfer.end_to_end)
```

---

### Webhooks

Gerencie webhooks para receber notificações de eventos.

#### Métodos Disponíveis

| Método | Descrição |
|--------|-----------|
| `list(params?)` | Lista webhooks com paginação e filtros |
| `get(uuid)` | Busca um webhook pelo UUID |
| `create(data)` | Cria um novo webhook |
| `delete(uuid)` | Remove um webhook |

#### Listar Webhooks

```python
response = client.webhooks.list({
    "status": "ACTIVE",
})
```

#### Criar Webhook

```python
from plowf import CreateWebhookData

webhook = client.webhooks.create(CreateWebhookData(
    url="https://api.seusite.com/webhooks/plowf",
    token="seu_token_secreto",  # opcional, para validação
))

print("UUID:", webhook.data.uuid)
```

#### Deletar Webhook

```python
client.webhooks.delete("e1afe0f4-9358-4a50-b0fd-55912ca86ee1")
```

---

## Tipos e Classes

### Configuração

```python
@dataclass
class PlowfConfig:
    api_key: str
    timeout: Optional[int] = None  # Padrão: 30
    retries: Optional[int] = None  # Padrão: 3
    verify_ssl: Optional[bool] = None  # Padrão: True
```

### Cobranças

```python
@dataclass
class Charge:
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
    history: List[StatusHistory]
    created_at: str
    updated_at: str

@dataclass
class CreateChargeData:
    type: Literal["pix"]
    value: int
    external_ref: Optional[str] = None
    final_beneficiary: Optional[FinalBeneficiary] = None

@dataclass
class RefundChargeData:
    value: Optional[int] = None  # Se não informado, estorna o valor total
```

### Transferências

```python
@dataclass
class Transfer:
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

@dataclass
class CreateTransferData:
    value: int
    pix_key: str
    account_uuid: Optional[str] = None
    external_ref: Optional[str] = None
    final_beneficiary: Optional[FinalBeneficiary] = None
```

### Webhooks

```python
@dataclass
class Webhook:
    uuid: str
    url: str
    token: str
    status: WebhookStatus
    created_at: str

@dataclass
class CreateWebhookData:
    url: str
    token: Optional[str] = None
```

### Tipos Comuns

```python
# Status de Cobranças e Transferências
ChargeStatus = Literal[
    "UNDEFINED", "PENDING", "PROCESSING", "PAID", "FAILED",
    "REFUNDED", "PARTIALLY_REFUNDED", "CANCELLED", "EXPIRED"
]

TransferStatus = ChargeStatus

# Status de Webhooks
WebhookStatus = Literal["ACTIVE", "INACTIVE"]

# Tipos de Cobrança/Transferência
ChargeType = Literal["UNDEFINED", "PIX"]
TransferType = Literal["UNDEFINED", "PIX"]

# Beneficiário Final
@dataclass
class FinalBeneficiary:
    name: str
    document: str

# Histórico de Status
@dataclass
class StatusHistory:
    status: str
    created_at: str

# Paginação
@dataclass
class PaginationMeta:
    current_page: int
    from_: int
    last_page: int
    per_page: int
    to: int
    total: int
```

---

## Tratamento de Erros

O SDK fornece classes de exceção específicas para cada tipo de falha:

```python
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

client = PlowfClient(PlowfConfig(api_key="sua_api_key"))

try:
    client.payments.create({"type": "pix", "value": -100})
except ValidationError as e:
    # Erro 422 - Dados inválidos
    print("Campos inválidos:", e.data)
except AuthenticationError as e:
    # Erro 401 - Token inválido ou expirado
    print("Verifique sua API Key")
except AuthorizationError as e:
    # Erro 403 - Sem permissão
    print("Sem permissão para esta ação")
except NotFoundError as e:
    # Erro 404 - Recurso não encontrado
    print("Recurso não existe")
except ServerError as e:
    # Erro 500 - Erro interno
    print("Erro no servidor, tente novamente")
except PlowfError as e:
    # Outros erros da API
    print("Erro:", e.message)
    print("Status:", e.status)
    print("Código:", e.code)
    print("Dados:", e.data)
```

### Classes de Exceção

| Classe | HTTP Status | Descrição |
|--------|-------------|-----------|
| `AuthenticationError` | 401 | Token inválido ou expirado |
| `AuthorizationError` | 403 | Sem permissão para o recurso |
| `NotFoundError` | 404 | Recurso não encontrado |
| `ValidationError` | 422 | Dados de entrada inválidos |
| `ServerError` | 500 | Erro interno do servidor |
| `PlowfError` | * | Classe base para todos os erros |

---

## Exemplos Completos

### Fluxo de Cobrança PIX

```python
from plowf import PlowfClient, PlowfConfig, ValidationError

client = PlowfClient(PlowfConfig(api_key="sua_api_key"))


def criar_cobranca(pedido_id: str, valor: int) -> dict:
    try:
        # 1. Criar cobrança
        response = client.payments.create({
            "type": "pix",
            "value": valor,
            "external_ref": pedido_id,
        })

        charge = response.data

        # 2. Retornar dados do PIX
        return {
            "uuid": charge.uuid,
            "pix_copia_cola": charge.payment.payload if charge.payment else None,
            "status": charge.status,
            "expires_at": charge.payment.expires_at if charge.payment else None,
        }
    except ValidationError as e:
        raise ValueError(f"Dados inválidos: {e.data}")


def verificar_pagamento(uuid: str) -> bool:
    response = client.payments.get(uuid)
    return response.data.status == "PAID"
```

### Fluxo de Transferência PIX

```python
from plowf import PlowfClient, PlowfConfig

client = PlowfClient(PlowfConfig(api_key="sua_api_key"))


def enviar_pix(chave_pix: str, valor: int, referencia: str) -> dict:
    response = client.transfers.create({
        "value": valor,
        "pix_key": chave_pix,
        "external_ref": referencia,
    })

    transfer = response.data

    return {
        "uuid": transfer.uuid,
        "status": transfer.status,
        "end_to_end": transfer.transfer.end_to_end if transfer.transfer else None,
    }
```

### Configurar Webhook

```python
from plowf import PlowfClient, PlowfConfig

client = PlowfClient(PlowfConfig(api_key="sua_api_key"))


def configurar_webhook():
    # Listar webhooks existentes
    response = client.webhooks.list()
    webhooks = response.data

    # Remover webhooks inativos
    for webhook in webhooks:
        if webhook.status == "INACTIVE":
            client.webhooks.delete(webhook.uuid)

    # Criar novo webhook
    response = client.webhooks.create({
        "url": "https://api.seusite.com/webhooks/plowf",
        "token": "token_para_validacao",
    })

    print("Webhook criado:", response.data.uuid)
```

---

## Suporte

- **Documentação da API:** [https://docs.plowf.com](https://docs.plowf.com)
- **Issues:** [GitHub Issues](https://github.com/plowf/sdk-python/issues)

## Licença

MIT © Plowf
