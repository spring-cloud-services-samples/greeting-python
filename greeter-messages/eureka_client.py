from cfenv import AppEnv
from oauth2 import OAuth2Client
from py_eureka_client.eureka_client import EurekaClient

class EurekaServerClient:
    def __init__(self, port: int):
        self.env = AppEnv()
        self.oauth_client = None
        self.credentials = None

        service_registry = self.env.get_service(label="p.service-registry")
        if not service_registry:
            raise ValueError("No 'p.service-registry' service instance found.")

        self.credentials = service_registry.credentials
        self.oauth_client = OAuth2Client(
            client_id=self.credentials['client_id'],
            client_secret=self.credentials['client_secret'],
            access_token_uri=self.credentials['access_token_uri'],
            on_err=self.on_err
        )

        self.client = EurekaClient(
            app_name=self.env.name,
            instance_port=port,
            eureka_server=self.credentials['uri']
        )

    def on_err(err_type: str, err: Exception):
        print(f"{err_type}::{err}")

    async def start(self):
        await self.client.start()

    async def stop(self):
        await self.client.stop()