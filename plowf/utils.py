"""
Utilitários do SDK Plowf
"""

from datetime import datetime
from typing import Any, Dict, Optional
from urllib.parse import urlencode


def to_query_string(params: Dict[str, Any]) -> str:
    """
    Converte um dicionário em query string.

    Args:
        params: Dicionário com parâmetros

    Returns:
        Query string formatada (ex: "?page=1&per_page=20")
    """
    filtered = {k: v for k, v in params.items() if v is not None}
    if not filtered:
        return ""
    return f"?{urlencode(filtered)}"


def parse_date(date: Optional[str]) -> Optional[datetime]:
    """
    Converte uma string ISO 8601 em datetime.

    Args:
        date: String de data no formato ISO 8601

    Returns:
        Objeto datetime ou None
    """
    if not date:
        return None
    try:
        return datetime.fromisoformat(date.replace("Z", "+00:00"))
    except ValueError:
        return None


def format_date(date: datetime) -> str:
    """
    Formata um datetime para string ISO 8601.

    Args:
        date: Objeto datetime

    Returns:
        String no formato ISO 8601
    """
    return date.isoformat()
