"""
Cliente HTTP para comunicação com a API Plowf
"""

from typing import Any, Dict, Optional, TypeVar

import requests
from requests.exceptions import RequestException

from ..exceptions import (
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    PlowfError,
    ServerError,
    ValidationError,
)
from .types import HttpClientConfig, RequestConfig

T = TypeVar("T")


class HttpClient:
    """Cliente HTTP para requisições à API."""

    def __init__(self, config: HttpClientConfig):
        self._config = config
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {config.api_key}",
            }
        )
        self._session.verify = config.verify_ssl

    def _handle_error(self, response: requests.Response) -> None:
        """Trata erros da resposta HTTP."""
        status = response.status_code
        try:
            data = response.json()
        except ValueError:
            data = None

        message = data.get("message", response.text) if isinstance(data, dict) else response.text

        if status == 401:
            raise AuthenticationError(message, data)
        elif status == 403:
            raise AuthorizationError(message, data)
        elif status == 404:
            raise NotFoundError(message, data)
        elif status == 422:
            raise ValidationError(message, data)
        elif status == 500:
            raise ServerError(message, data)
        else:
            raise PlowfError(message, status, "UNKNOWN_ERROR", data)

    def _request(
        self,
        method: str,
        url: str,
        data: Optional[Any] = None,
        config: Optional[RequestConfig] = None,
    ) -> Any:
        """Executa uma requisição HTTP."""
        full_url = f"{self._config.base_url}{url}"

        kwargs: Dict[str, Any] = {
            "timeout": self._config.timeout,
        }

        if config and config.headers:
            kwargs["headers"] = config.headers

        if config and config.params:
            kwargs["params"] = config.params

        if data is not None:
            kwargs["json"] = data

        try:
            response = self._session.request(method, full_url, **kwargs)

            if not response.ok:
                self._handle_error(response)

            if response.status_code == 204:
                return {}

            return response.json()

        except RequestException as e:
            raise PlowfError(str(e), 0, "REQUEST_ERROR", None)

    def get(self, url: str, config: Optional[RequestConfig] = None) -> Any:
        """Executa uma requisição GET."""
        return self._request("GET", url, config=config)

    def post(
        self, url: str, data: Optional[Any] = None, config: Optional[RequestConfig] = None
    ) -> Any:
        """Executa uma requisição POST."""
        return self._request("POST", url, data=data, config=config)

    def put(
        self, url: str, data: Optional[Any] = None, config: Optional[RequestConfig] = None
    ) -> Any:
        """Executa uma requisição PUT."""
        return self._request("PUT", url, data=data, config=config)

    def patch(
        self, url: str, data: Optional[Any] = None, config: Optional[RequestConfig] = None
    ) -> Any:
        """Executa uma requisição PATCH."""
        return self._request("PATCH", url, data=data, config=config)

    def delete(self, url: str, config: Optional[RequestConfig] = None) -> Any:
        """Executa uma requisição DELETE."""
        return self._request("DELETE", url, config=config)
