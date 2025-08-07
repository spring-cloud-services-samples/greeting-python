import os
import urllib.request
import logging
from cfenv import AppEnv
from oauth2 import OAuth2Client
import py_eureka_client.eureka_client as eureka_client
import py_eureka_client.http_client as http_client
from urllib.error import URLError
from typing import Union

logger = logging.getLogger(__name__)

class _OAuth2HttpClient(http_client.HttpClient):
    """
    A custom http client that uses OAuth2 to authenticate requests.
    """

    def __init__(self, credentials: dict):
        self.oauth_client = OAuth2Client(
            client_id=credentials['client_id'],
            client_secret=credentials['client_secret'],
            access_token_uri=credentials['access_token_uri']
        )

    async def urlopen(self, request: Union[str, http_client.HttpRequest] = None,
                      data: bytes = None, timeout: float = None) -> http_client.HttpResponse:
        if isinstance(request, http_client.HttpRequest):
            req = request
        elif isinstance(request, str):
            req = http_client.HttpRequest(request, headers={'Accept-Encoding': 'gzip'})
        else:
            raise URLError("Invalid URL")

        req = req._to_urllib_request()
        req.add_header("Connection", "close")
        req.add_header("Authorization", f"Bearer {self.oauth_client.get_access_token()}")
        res = urllib.request.urlopen(req, data=data, timeout=timeout)
        return http_client.HttpResponse(res)

def _on_err(err_type: str, err: Exception):
    logger.error(f"Eureka client error - Type: {err_type}, Error: {err}")
    if err_type in (eureka_client.ERROR_REGISTER, eureka_client.ERROR_DISCOVER):
        eureka_client.stop()

def init_client():
    """
    Initializes the eureka client.
    """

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
    """
    Calls a service with the given name and path.
    """
    try:
        return eureka_client.do_service(app_name=name, service=path, prefer_https=True)
    except urllib.request.HTTPError as e:
        logger.error(f"Error calling service {name} at {path}: {e}")
        raise e