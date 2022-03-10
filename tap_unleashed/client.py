"""REST client handling, including hotglueStream base class."""

import requests
from pathlib import Path
from typing import Any, Dict, Optional, Union, List, Iterable

from memoization import cached

from singer_sdk.helpers.jsonpath import extract_jsonpath
from singer_sdk.streams import RESTStream
from singer_sdk.authenticators import APIKeyAuthenticator

# for encoding the api key for signature
import hmac
import hashlib
import base64

SCHEMAS_DIR = Path(__file__).parent / Path("./schemas")


class hotglueStream(RESTStream):
    """hotglue stream class."""

    # TODO: Set the API's base URL here:
    url_base = "https://api.unleashedsoftware.com"

    # OR use a dynamic url_base:
    # @property
    # def url_base(self) -> str:
    #     """Return the API URL root, configurable via tap settings."""
    #     return self.config["api_url"]

    records_jsonpath = "$[*]"  # Or override `parse_response`.
    next_page_token_jsonpath = "$.next_page"  # Or override `get_next_page_token`.

    # @property
    # def authenticator(self) -> APIKeyAuthenticator:
    #     """Return a new authenticator object."""
    #     return APIKeyAuthenticator.create_for_stream(
    #         self,
    #         key="x-api-key",
    #         value=self.config.get("api_key"),
    #         location="header"
    #     )

    def unleashed_api_get_request(self, url_base, page_number, url_param):
        # keys
        unleashed_api_id = self.config.get("api-auth-id")
        unleashed_api_key = self.config.get("api-auth-signature")
        # Create url
        url_path = url_base + "/" + str(page_number) + "/"
        url = "https://api.unleashedsoftware.com/" + url_path + "?" + url_param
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
        # If not using an authenticator, you may also provide inline auth headers:
        # headers["Private-Token"] = self.config.get("auth_token")
        url_base = "Products/Page"
        unleashed_header = self.unleashed_api_get_request(url_base, 1, "")
        headers.update(unleashed_header)
        return headers

    def get_next_page_token(
        self, response: requests.Response, previous_token: Optional[Any]
    ) -> Optional[Any]:
        """Return a token for identifying next page or None if no more pages."""
        # TODO: If pagination is required, return a token which can be used to get the
        #       next page. If this is the final page, return "None" to end the
        #       pagination loop.
        if previous_token is None:
            next_page_token = 2
        else:
            next_page_token = previous_token + 1
          

        res = response.json()
        if "Pagination" in res.keys():
            if res["Pagination"]["NumberOfPages"] == 1 :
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
            self.path = "/".join(self.path.split('/')[:-1]) + '/' + str(next_page_token)
        return params

    def prepare_request_payload(
        self, context: Optional[dict], next_page_token: Optional[Any]
    ) -> Optional[dict]:
        """Prepare the data payload for the REST API request.

        By default, no payload will be sent (return None).
        """
        # TODO: Delete this method if no payload is required. (Most REST APIs.)
        return None

    def parse_response(self, response: requests.Response) -> Iterable[dict]:
        """Parse the response and return an iterator of result rows."""
        # TODO: Parse response body and return a set of records.
        yield from extract_jsonpath(self.records_jsonpath, input=response.json())

    def post_process(self, row: dict, context: Optional[dict]) -> dict:
        """As needed, append or transform raw data to match expected structure."""
        # TODO: Delete this method if not needed.
        return row
