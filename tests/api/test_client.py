from src.dnd_api.api import client
from unittest.mock import MagicMock, patch

import requests
import pytest
from pydantic import BaseModel, ValidationError


class MockResponseModel(BaseModel):
    message: str
    status: int


@pytest.fixture
def mock_api_groups():
    """Mock all group classes to be passed to the client"""
    with (
        patch("src.dnd_api.api.client.SpellsGroup") as mock_spells,
    ):
        yield {
            "spells": mock_spells,
        }


@pytest.fixture
def dnd_client(mock_api_groups):
    return client.DnDApiClient(edition="2014")


@pytest.mark.parametrize(
    ("edition", "is_valid"), [("2014", True), ("2015", False), ("2024", True)]
)
def test__client_config(edition: str, is_valid: bool):
    if not is_valid:
        with pytest.raises(ValidationError):
            client.ClientConfig(edition=edition)

    else:
        config = client.ClientConfig(edition=edition)
        assert isinstance(config, client.ClientConfig)
        assert config.edition == edition
        assert config.base_url == f"https://www.dnd5eapi.co/api/{edition}"


@pytest.mark.parametrize(
    ("edition", "is_valid"), [("2014", True), ("2015", False), ("2024", True)]
)
def test__client_instantiation(edition: str, is_valid: bool):
    if not is_valid:
        with pytest.raises(ValidationError):
            client.DnDApiClient(edition=edition)

    else:
        client_ = client.DnDApiClient(edition=edition)
        assert isinstance(client_, client.DnDApiClient)
        assert client_.config.edition == edition
        assert client_.config.base_url == f"https://www.dnd5eapi.co/api/{edition}"


def test__add_query_params():
    client_ = client.DnDApiClient()
    query_params = {
        "foo": "string",
        "bar": 12,
        "baz": False,
    }

    query_str = client_._add_query_params(query_params)
    assert query_str == "?foo=string&bar=12&baz=false"

    full_query = client_._add_query_params(query_params, url=client_.config.base_url)
    assert full_query == f"{client_.config.base_url}?foo=string&bar=12&baz=false"


def test__client__initialises_groups():
    with patch("src.dnd_api.api.client.SpellsGroup") as spell_mock:
        client_ = client.DnDApiClient()
        spell_mock.assert_called_once_with(client_)


def test__request__calls_correct_url(dnd_client):
    with patch("src.dnd_api.api.client.requests.request") as mock_request:
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": "test"}
        mock_request.return_value = mock_response

        dnd_client.request("GET", "spells")

        mock_request.assert_called_once_with(
            "GET",
            "https://www.dnd5eapi.co/api/2014/spells",
        )


def test__request__passes_kwargs_to_requests(dnd_client):
    with patch("src.dnd_api.api.client.requests.request") as mock_request:
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": "test"}
        mock_request.return_value = mock_response

        dnd_client.request("POST", "spells", json={"name": "test"}, timeout=30)

        mock_request.assert_called_once_with(
            "POST",
            "https://www.dnd5eapi.co/api/2014/spells",
            json={"name": "test"},
            timeout=30,
        )


def test__request__constructs_query_path(dnd_client):
    with patch("src.dnd_api.api.client.requests.request") as mock_request:
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": "test"}
        mock_request.return_value = mock_response

        dnd_client.request("POST", "spells", query_params={"name": "test", "level": 3})

        mock_request.assert_called_once_with(
            "POST",
            "https://www.dnd5eapi.co/api/2014/spells?name=test&level=3",
        )


def test__request__raises_http_error_with_json_detail(dnd_client):
    with patch("src.dnd_api.api.client.requests.request") as mock_request:
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_response.json.return_value = {"error": "Resource not found"}
        mock_request.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="Resource not found"):
            dnd_client.request("GET", "missing")


def test__request__returns_validated_model(dnd_client):
    with patch("src.dnd_api.api.client.requests.request") as mock_request:
        mock_response = MagicMock()
        mock_response.json.return_value = {"message": "success", "status": 200}
        mock_request.return_value = mock_response

        result = dnd_client.request("GET", "test", model=MockResponseModel)

        assert isinstance(result, MockResponseModel)
        assert result.message == "success"
        assert result.status == 200
