import logging
import typing as t

import requests
from pydantic import BaseModel

from dnd_api.api import types
from dnd_api.api.groups.spells import SpellsGroup


T = t.TypeVar("T", bound=BaseModel)
logger = logging.getLogger(__name__)


class ClientConfig(BaseModel):
    edition: types.Editions = "2014"

    @property
    def base_url(self):
        return f"https://www.dnd5eapi.co/api/{self.edition}"


class DnDApiClient:
    """
    Main client for interacting with the DnD API
    """

    def __init__(self, edition: types.Editions = "2014"):
        """
        Initializes the client with an edition
        :param edition: String of the rules edition (2014 or 2024)
        """
        self.config: ClientConfig = ClientConfig(edition=edition)

        # Command groups
        self.spells = SpellsGroup(self)

    @staticmethod
    def _add_query_params(
        query_params: dict[str, t.Any], url: str | None = None
    ) -> str:
        """
        Convert a dictionary of query parameters to a URL query string, appending to a URL if given,
            otherwise returning just the query construction
        """
        base = url or ""
        query = "&".join(f"{k}={str(v)}" for k, v in query_params.items())

        return f"{base}?{query}".lower()

    def request(
        self,
        method: str,
        path: str,
        model: type[T] | None = None,
        query_params: dict[str, t.Any] | None = None,
        **kwargs: t.Any,
    ) -> T:
        """
        Make a request to the DnD API.

        Args:
            method (str): HTTP method (GET, POST, PUT, DELETE).
            path (str): API endpoint path.
            model (type[T] | None): Optional Pydantic model to validate the response.
            query_params (dict[str, t.Any]): Optional query parameters to be converted to a URL query string
            **kwargs: Additional arguments passed to requests.request.

        Returns:
            T: Validated response model or raw JSON response.
        """
        url = f"{self.config.base_url}/{path}"

        if query_params:
            url = self._add_query_params(query_params, url)

        logger.info(f"Sending request: {method} {url}")
        resp = requests.request(method, url, **kwargs)

        try:
            resp.raise_for_status()

        except requests.HTTPError as e:
            try:
                error_detail = resp.json()
                logger.exception(f"API request failed:\nResponse: {error_detail}")
                raise requests.HTTPError(
                    f"{e}\nResponse: {error_detail}", response=e.response
                ) from e
            except ValueError:
                logger.exception(f"API request failed:\nResponse: {resp.text}")
                raise requests.HTTPError(
                    f"{e}\nResponse: {resp.text}", response=e.response
                ) from e

        json = resp.json()

        if model:
            result = model.model_validate(json)
            if "status_code" in model.model_fields:
                result.status_code = resp.status_code
            return result

        return json
