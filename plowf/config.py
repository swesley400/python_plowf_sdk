"""
Configuracao do SDK Plowf
"""

from dataclasses import dataclass
from typing import Optional

BASE_URL = "https://app.plowf.com/api/v1"

DEFAULT_TIMEOUT = 30
DEFAULT_RETRIES = 3


@dataclass
class PlowfConfig:
    """Configuracao do cliente Plowf."""

    api_key: str
    base_url: Optional[str] = None
    timeout: Optional[int] = None
    retries: Optional[int] = None
    verify_ssl: Optional[bool] = None

    def __post_init__(self):
        if self.timeout is None:
            self.timeout = DEFAULT_TIMEOUT
        if self.retries is None:
            self.retries = DEFAULT_RETRIES
        if self.verify_ssl is None:
            self.verify_ssl = True


def merge_config(config: PlowfConfig) -> dict:
    """Mescla configuracao com valores padrao."""

    return {
        "base_url": config.base_url if config.base_url is not None else BASE_URL,
        "api_key": config.api_key,
        "timeout": config.timeout if config.timeout is not None else DEFAULT_TIMEOUT,
        "retries": config.retries if config.retries is not None else DEFAULT_RETRIES,
        "verify_ssl": config.verify_ssl if config.verify_ssl is not None else True,
    }
