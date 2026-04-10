"""
Tipos do cliente HTTP
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class HttpClientConfig:
    """Configuração do cliente HTTP."""

    base_url: str
    api_key: str
    timeout: int = 30
    retries: int = 3
    verify_ssl: bool = True


@dataclass
class RequestConfig:
    """Configuração de requisição."""

    headers: Optional[Dict[str, str]] = None
    params: Optional[Dict[str, Any]] = None
    skip_auth: bool = False


@dataclass
class HttpResponse:
    """Resposta HTTP."""

    data: Any
    status: int
    headers: Dict[str, str]
