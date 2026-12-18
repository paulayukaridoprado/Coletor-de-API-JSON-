import time
import logging
from typing import Any, Dict, Optional
import requests

logger = logging.getLogger(__name__)


class APIClient:
    #Cliente HTTP com timeout e retry para APIs JSON

    def __init__(
        self,
        base_url: str,
        timeout: int = 10,
        max_retries: int = 3,
        backoff_factor: float = 1.5,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def get_json(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        attempt = 0

        while True:
            attempt += 1
            try:
                logger.info("GET %s (tentativa %d/%d)", url, attempt, self.max_retries)
                response = self.session.get(url, params=params, timeout=self.timeout)

                if response.status_code == 429 or 500 <= response.status_code < 600:
                    raise requests.HTTPError(
                        f"Status temporário {response.status_code}", response=response
                    )

                response.raise_for_status()
                return response.json()

            except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
                status = getattr(getattr(exc, "response", None), "status_code", None)
                retriable = status is None or status == 429 or (500 <= status < 600)

                if not retriable or attempt >= self.max_retries:
                    logger.error("Falha definitiva em %s: %s", url, exc)
                    raise

                wait = self.backoff_factor ** attempt
                logger.warning("Erro (%s). Aguardando %.1fs para tentar novamente...", exc, wait)
                time.sleep(wait)