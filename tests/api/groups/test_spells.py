from unittest.mock import MagicMock
from datetime import datetime as dt

import pytest

from dnd_api.api.groups import spells
from dnd_api.api import models


@pytest.fixture
def mock_client():
    return MagicMock()


@pytest.fixture
def mock_spells(mock_client):
    return spells.SpellsGroup(mock_client)


@pytest.fixture
def mock_fireball() -> models.SpellResponse:
    return models.SpellResponse(
        index="fireball",
        name="Fireball",
        desc=["Some spell"],
        higher_level=["What happens when you upcast"],
        range="150 feet",
        components=["V", "S", "M"],
        material="Some materials",
        ritual=False,
        concentration=False,
        duration="Instantaneous",
        casting_time="1 action",
        level=3,
        damage=[
            models.DamageType(
                damage_type=models.ApiReference(
                    index="fire", name="Fire", url="api/2014/damage-types/fire"
                ),
                damage_at_slot_level={
                    3: "8d6",
                    4: "10d6",
                },
            )
        ],
        dc=models.DifficultyCheck(
            dc_success="half",
            dc_type=models.ApiReference(
                index="dex", name="Dex", url="api/2014/difficulty-checks/dex"
            ),
        ),
        area_of_effect=models.AreaOfEffect(
            type="sphere",
            size=20,
        ),
        school=models.ApiReference(
            index="evocation", name="Evocation", url="api/2014/magic-schools/evocation"
        ),
        classes=[
            models.ApiReference(
                index="sorcerer", name="Sorcererer", url="api/2014/classes/sorcerer"
            )
        ],
        subclasses=[
            models.ApiReference(
                index="fiend", name="Fiend", url="api/2014/subclasses/fiend"
            )
        ],
        url="api/2014/spells/fireball",
        updated_at=dt.now().isoformat(),
    )


def test__spells__initialisation(mock_client):
    spell_group = spells.SpellsGroup(mock_client)

    assert spell_group.base_url == "spells"
    assert spell_group._client == mock_client


def test__spells__get_with_name(mock_spells, mock_client, mock_fireball):
    mock_client.request.return_value = mock_fireball

    mock_spells.get(spell_name="fireball")

    mock_client.request.assert_called_once_with(
        method="GET",
        path="spells/fireball",
        model=models.SpellResponse,
    )


def test__spells__get_with_no_params(mock_spells, mock_client):
    mock_client.request.return_value = models.ListResponse(
        count=1,
        results=[
            models.ApiReference(
                index="fireball", name="Fireball", url="api/2014/spells/fireball"
            )
        ],
    )

    mock_spells.get()
    mock_client.request.assert_called_once_with(
        method="GET",
        path="spells",
        model=models.ListResponse,
        query_params={},
    )


def test_spells__with_query_params(mock_spells, mock_client):
    mock_client.request.return_value = models.ListResponse(
        count=1,
        results=[
            models.ApiReference(
                index="fireball", name="Fireball", url="api/2014/spells/fireball"
            )
        ],
    )

    mock_spells.get(level=3, school=None)
    mock_client.request.assert_called_once_with(
        method="GET",
        path="spells",
        model=models.ListResponse,
        query_params={"level": 3},
    )
