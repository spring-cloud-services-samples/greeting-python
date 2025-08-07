"""OAuth2 client for handling client credentials flow with token caching."""

import time
import logging
from typing import Optional
import requests

logger = logging.getLogger(__name__)

class OAuth2Client:
    """OAuth 2.0 client for handling client credentials flow with token caching."""

    def __init__(self, client_id: str, client_secret: str, access_token_uri: str):
        """Initialize the OAuth2 client."""
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token_uri = access_token_uri
        self.access_token: Optional[str] = None
        self.token_expires_at: Optional[float] = None

    def _is_token_expired(self, buffer_seconds: int = 30) -> bool:
        """Check if the current token is expired or will expire soon."""
        if not self.access_token or not self.token_expires_at:
            return True

        # Add buffer time to refresh token before it actually expires
        return time.time() >= (self.token_expires_at - buffer_seconds)

    def _request_new_token(self) -> str:
        """Request a new access token from the OAuth server."""
        # Prepare token request
        token_data = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret
        }

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        try:
            response = requests.post(
                self.access_token_uri,
                data=token_data,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()

            token_response = response.json()
            self.access_token = token_response.get('access_token')

            # Calculate expiration time
            expires_in = token_response.get('expires_in', 3600)  # Default to 1 hour
            self.token_expires_at = time.time() + expires_in

            if not self.access_token:
                logger.error("No access token received")
                raise ValueError("No access token received")

            return self.access_token
        except requests.exceptions.RequestException as e:
            logger.error("Failed to get access token: %s", e)
            raise ValueError(f"Failed to get access token: {e}") from e

    def get_access_token(self) -> str:
        """Get OAuth 2.0 access token using client credentials flow."""
        # Check if we have a valid cached token
        if not self._is_token_expired():
            return self.access_token
        # Token is expired or doesn't exist, get a new one
        return self._request_new_token()

    def clear_cache(self) -> None:
        """Clear the cached token."""
        self.access_token = None
        self.token_expires_at = None
