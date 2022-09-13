"""REST client handling, including hotglueStream base class."""

import base64
import hashlib
import hmac
from typing import Any, Dict, Optional

import requests
from singer_sdk.streams import RESTStream


class UnleashedStream(RESTStream):
    """hotglue stream class."""

    url_base = "https://api.unleashedsoftware.com"

    records_jsonpath = "$[*]"
    next_page_token_jsonpath = "$.next_page"

    def unleashed_api_get_request(self, url_base, page_number, url_param):
        # keys
        unleashed_api_id = self.config.get("api-auth-id")
        unleashed_api_key = self.config.get("api-auth-signature")
        # Create url
        signature = hmac.new(
            unleashed_api_key.encode("utf-8"), url_param.encode("utf-8"), hashlib.sha256
        )
        # Create auth token using url params and api key
        auth_token = signature.digest()
        auth_token64 = base64.b64encode(auth_token)
        # set request headers
        headers = {
            "Accept": "application/json",
            "api-auth-id": unleashed_api_id,
            "api-auth-signature": auth_token64,
            "Content-Type": "application/json",
        }

        return headers

    @property
    def http_headers(self) -> dict:
        """Return the http headers needed."""
        headers = {}
        if "user_agent" in self.config:
            headers["User-Agent"] = self.config.get("user_agent")
        url_base = "Products/Page"
        unleashed_header = self.unleashed_api_get_request(url_base, 1, "")
        headers.update(unleashed_header)
        return headers

    def get_next_page_token(
        self, response: requests.Response, previous_token: Optional[Any]
    ) -> Optional[Any]:
        """Return a token for identifying next page or None if no more pages."""
        if previous_token is None:
            next_page_token = 2
        else:
            next_page_token = previous_token + 1

        res = response.json()
        if "Pagination" in res.keys():
            if res["Pagination"]["NumberOfPages"] == 1:
                return None
            elif next_page_token > res["Pagination"]["NumberOfPages"]:
                return None
        else:
            return None
        return next_page_token

    def get_url_params(
        self, context: Optional[dict], next_page_token: Optional[Any]
    ) -> Dict[str, Any]:
        """Return a dictionary of values to be used in URL parameterization."""
        params: dict = {}
        if next_page_token:
            self.path = "/".join(self.path.split("/")[:-1]) + "/" + str(next_page_token)
        return params
