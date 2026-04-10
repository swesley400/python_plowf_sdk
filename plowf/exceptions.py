"""
Exceções do SDK Plowf
"""

from typing import Any, Optional


class PlowfError(Exception):
    """Classe base para todos os erros do Plowf."""

    def __init__(
        self,
        message: str,
        status: int = 0,
        code: str = "UNKNOWN_ERROR",
        data: Optional[Any] = None,
    ):
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code
        self.data = data

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"

    def __repr__(self) -> str:
        return f"PlowfError(message={self.message!r}, status={self.status}, code={self.code!r})"


class AuthenticationError(PlowfError):
    """Erro 401 - Token inválido ou expirado."""

    def __init__(self, message: str = "Não autenticado", data: Optional[Any] = None):
        super().__init__(message, status=401, code="UNAUTHENTICATED", data=data)


class AuthorizationError(PlowfError):
    """Erro 403 - Sem permissão para o recurso."""

    def __init__(self, message: str = "Não autorizado", data: Optional[Any] = None):
        super().__init__(message, status=403, code="UNAUTHORIZED", data=data)


class NotFoundError(PlowfError):
    """Erro 404 - Recurso não encontrado."""

    def __init__(
        self, message: str = "Recurso não encontrado", data: Optional[Any] = None
    ):
        super().__init__(message, status=404, code="NOT_FOUND", data=data)


class ValidationError(PlowfError):
    """Erro 422 - Dados de entrada inválidos."""

    def __init__(self, message: str = "Erro de validação", data: Optional[Any] = None):
        super().__init__(message, status=422, code="VALIDATION_ERROR", data=data)


class ServerError(PlowfError):
    """Erro 500 - Erro interno do servidor."""

    def __init__(
        self, message: str = "Erro interno do servidor", data: Optional[Any] = None
    ):
        super().__init__(message, status=500, code="SERVER_ERROR", data=data)
