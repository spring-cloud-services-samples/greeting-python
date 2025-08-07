"""Eureka client integration for service discovery and registration."""

import os
import urllib.request
import logging
from typing import Union
from urllib.error import URLError

from cfenv import AppEnv
from oauth2 import OAuth2Client
from py_eureka_client import eureka_client, http_client

logger = logging.getLogger(__name__)

class _OAuth2HttpClient(http_client.HttpClient):
    """
    A custom http client that uses OAuth2 to authenticate requests.
    """

    def __init__(self, credentials: dict):
        """Initialize the OAuth2 HTTP client with credentials."""
        self.oauth_client = OAuth2Client(
            client_id=credentials['client_id'],
            client_secret=credentials['client_secret'],
            access_token_uri=credentials['access_token_uri']
        )

    async def urlopen(self, request: Union[str, http_client.HttpRequest] = None,
                      data: bytes = None, timeout: float = None) -> http_client.HttpResponse:
        """Open a URL with OAuth2 authentication."""
        if isinstance(request, http_client.HttpRequest):
            req = request
        elif isinstance(request, str):
            req = http_client.HttpRequest(request, headers={'Accept-Encoding': 'gzip'})
        else:
            raise URLError("Invalid URL")

        req = req._to_urllib_request()  # pylint: disable=protected-access
        req.add_header("Connection", "close")
        req.add_header("Authorization", f"Bearer {self.oauth_client.get_access_token()}")
        with urllib.request.urlopen(req, data=data, timeout=timeout) as res:
            return http_client.HttpResponse(res)

    def get_oauth_client(self):
        """Get the OAuth2 client instance."""
        return self.oauth_client

def _on_err(err_type: str, err: Exception):
    """Handle Eureka client errors."""
    logger.error("Eureka client error - Type: %s, Error: %s", err_type, err)
    if err_type in (eureka_client.ERROR_REGISTER, eureka_client.ERROR_DISCOVER):
        eureka_client.stop()

def init_client():
    """Initialize the eureka client."""
    env = AppEnv()

    service_registry = env.get_service(label="p.service-registry")
    if not service_registry:
        raise ValueError("No 'p.service-registry' service instance found.")

    credentials = service_registry.credentials

    http_client.set_http_client(_OAuth2HttpClient(credentials))

    eureka_client.init(
        app_name=env.name,
        instance_host=env.uris[0],
        instance_ip=os.getenv('CF_INSTANCE_INTERNAL_IP'),
        instance_id=f"{env.uris[0]}:{env.app.get('instance_id') or '0'}",
        instance_unsecure_port_enabled=True,
        instance_port=80,
        instance_secure_port_enabled=True,
        instance_secure_port=443,
        vip_adr='UNKNOWN',
        secure_vip_addr='UNKNOWN',
        eureka_server=credentials['uri'],
        on_error=_on_err
    )

def call_service(name: str, path: str):
    """Call a service with the given name and path."""
    try:
        return eureka_client.do_service(app_name=name, service=path, prefer_https=True)
    except urllib.request.HTTPError as e:
        logger.error("Error calling service %s at %s: %s", name, path, e)
        raise e
