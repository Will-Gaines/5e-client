from __future__ import annotations

import logging
import typing as t

if t.TYPE_CHECKING:
    from dnd_api.api.client import DnDApiClient

from dnd_api.api.models import SpellResponse, ListResponse

logger = logging.getLogger(__file__)


# TODO: Start adding tests
class SpellsGroup:
    def __init__(self, client: DnDApiClient) -> None:
        self._client = client
        self.base_url = "spells"

    def get(
        self,
        spell_name: str | None = None,
        level: int | None = None,
        school: str | None = None,
    ) -> SpellResponse | ListResponse:
        if spell_name:
            spell_name = spell_name.lower()
            logger.debug(
                f"Spell name {spell_name} provided. Requesting for specific spell"
            )
            return self._client.request(
                method="GET",
                path=f"{self.base_url}/{spell_name}",
                model=SpellResponse,
            )

        else:
            query_params = {
                k: v
                for k, v in {"level": level, "school": school}.items()
                if v is not None
            }
            logger.debug(
                f"Spell name not provided, querying all spells with query params {query_params}"
            )

            return self._client.request(
                method="GET",
                path=self.base_url,
                model=ListResponse,
                query_params=query_params,
            )
