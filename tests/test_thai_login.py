"""Thailand logs in differently from every other region.

The expected values are the MG Thailand app's own login request, captured on
24 Dec 2026 with a made-up number and password.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from saic_ismart_client_ng import SaicApi
from saic_ismart_client_ng.api.schema import LoginResp
from saic_ismart_client_ng.model import SaicApiConfiguration

EU_HEADER = "Basic c3dvcmQ6c3dvcmRfc2VjcmV0"
THAI_HEADER = "Basic YXBwOmFwcF9zZWNyZXQ="
PASSWORD = "Test12345"  # noqa: S105


async def _login(config: SaicApiConfiguration) -> tuple[dict[str, str], dict[str, str]]:
    api = SaicApi(config)
    reply = LoginResp(access_token="token", expires_in=3600)  # noqa: S106
    with patch.object(
        SaicApi, "execute_api_call", new=AsyncMock(return_value=reply)
    ) as call:
        await api.login()
    await api.close()
    assert call.await_args is not None
    sent = call.await_args.kwargs
    return sent["form_body"], sent["headers"]


def _thai(
    number: str = "0812345678", password: str = PASSWORD, **kwargs: Any
) -> SaicApiConfiguration:
    return SaicApiConfiguration.mg_th(
        number, password, username_is_email=False, phone_country_code="66", **kwargs
    )


@pytest.mark.asyncio
async def test_thai_login_matches_the_apps_own() -> None:
    body, headers = await _login(_thai(push_token="abc:APA91xyz"))  # noqa: S106
    assert body == {
        "grant_type": "password",
        "username": "0812345678",
        "password": "VGVzdDEyMzQ1",
        "scope": "all",
        "deviceId": "abc:APA91xyz###AndroidThaiBom3",
        "deviceType": "1",
        "loginType": "1",
        "countryCode": "66",
    }
    assert headers["Authorization"] == THAI_HEADER


@pytest.mark.asyncio
async def test_thai_login_without_a_push_token() -> None:
    body, headers = await _login(_thai())
    assert body["deviceId"].startswith("simulator")
    assert body["deviceId"].endswith("###com.saicmotor.ismartthai")
    assert body["deviceType"] == "0"
    assert headers["Authorization"] == THAI_HEADER


@pytest.mark.asyncio
@pytest.mark.parametrize("typed", ["0812345678", "812345678"])
async def test_thai_numbers_are_sent_with_their_leading_zero(typed: str) -> None:
    body, _ = await _login(_thai(typed))
    assert body["username"] == "0812345678"


@pytest.mark.asyncio
async def test_a_thai_password_that_is_not_ascii() -> None:
    body, _ = await _login(_thai(password="รหัส1"))  # noqa: S106
    assert body["password"] == "4Lij4Lir4Lix4LiqMQ=="  # noqa: S105


@pytest.mark.asyncio
async def test_the_base64_password_survives_the_form_encoding() -> None:
    # "=" and "+" mean something in a form body, so they must arrive escaped.
    api = SaicApi(_thai(password="~~~ÿ1"))  # noqa: S106 - base64: fn5+w78x
    seen: list[httpx.Request] = []

    async def send(_self: object, request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            200,
            request=request,
            json={"code": 0, "data": {"access_token": "t", "expires_in": 3600}},
        )

    with patch("saic_ismart_client_ng.net.client.SaicApiClient.send", new=send):
        await api.login()
    await api.close()
    assert b"password=fn5%2Bw78x" in seen[0].content


@pytest.mark.asyncio
@pytest.mark.parametrize("region", ["eu", "au", "tr", "br"])
async def test_every_other_region_is_unchanged(region: str) -> None:
    config = SaicApiConfiguration(
        "712345678",
        PASSWORD,
        username_is_email=False,
        phone_country_code="44",
        region=region,
    )
    body, headers = await _login(config)
    assert body["username"] == "712345678"
    assert body["password"] == "f988c245b3c789a608b34cd1b7c1b612542dbd09"  # noqa: S105
    assert body["language"] == "EN"
    assert headers["Authorization"] == EU_HEADER
