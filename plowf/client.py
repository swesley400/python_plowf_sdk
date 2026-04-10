"""
Cliente principal do SDK Plowf
"""

from .config import PlowfConfig, merge_config
from .http.http_client import HttpClient
from .http.types import HttpClientConfig
from .resources.payments import PaymentsService
from .resources.transfers import TransfersService
from .resources.webhooks import WebhooksService
from .resources.meds import MedsService
from .resources.pix_keys import PixKeysService


class PlowfClient:
    """
    Cliente principal para integração com a API do Plowf.

    Exemplo de uso:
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
    """

    def __init__(self, config: PlowfConfig):
        """
        Inicializa o cliente Plowf.

        Args:
            config: Configuração do cliente (api_key, timeout, retries, verify_ssl)
        """
        merged = merge_config(config)

        http_config = HttpClientConfig(
            base_url=merged["base_url"],
            api_key=merged["api_key"],
            timeout=merged["timeout"],
            retries=merged["retries"],
            verify_ssl=merged["verify_ssl"],
        )

        self._http = HttpClient(http_config)
        self._config = merged

        self.payments = PaymentsService(self._http)
        self.transfers = TransfersService(self._http)
        self.webhooks = WebhooksService(self._http)
        self.meds = MedsService(self._http)
        self.pix_keys = PixKeysService(self._http)
