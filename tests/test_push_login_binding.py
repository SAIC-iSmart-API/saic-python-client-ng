# ruff: noqa: S105, S106 - fake tokens in tests
from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, patch

import pytest

from saic_ismart_client_ng import SaicApi
from saic_ismart_client_ng.api.schema import LoginResp
from saic_ismart_client_ng.exceptions import SaicApiException
from saic_ismart_client_ng.model import SaicApiConfiguration

if TYPE_CHECKING:
    from collections.abc import Callable


async def _login_body(config: SaicApiConfiguration) -> dict[str, str]:
    api = SaicApi(config)
    reply = LoginResp(access_token="token", expires_in=3600)
    with patch.object(
        SaicApi, "execute_api_call", new=AsyncMock(return_value=reply)
    ) as call:
        await api.login()
    await api.close()
    assert call.await_args is not None
    body: dict[str, str] = call.await_args.kwargs["form_body"]
    return body


@pytest.mark.asyncio
async def test_login_without_push_token_is_unchanged() -> None:
    body = await _login_body(SaicApiConfiguration("user@example.com", "password"))
    assert body["deviceType"] == "0"
    assert body["deviceId"].startswith("simulator")
    assert body["deviceId"].endswith("###com.saicmotor.europecar")


@pytest.mark.asyncio
async def test_login_without_push_token_keeps_the_device_app_id() -> None:
    config = SaicApiConfiguration.maxus_eu("user@example.com", "password")
    body = await _login_body(config)
    assert body["deviceType"] == "0"
    assert body["deviceId"].endswith("###com.saicmaxus.ismarteu")


@pytest.mark.asyncio
async def test_login_with_push_token_binds_it_like_the_android_app() -> None:
    config = SaicApiConfiguration.mg_eu(
        "user@example.com", "password", push_token="abc:APA91xyz"
    )
    body = await _login_body(config)
    assert body["deviceId"] == "abc:APA91xyz###europecar"
    assert body["deviceType"] == "1"


@pytest.mark.asyncio
async def test_push_token_can_be_changed_between_logins() -> None:
    config = SaicApiConfiguration.mg_eu("user@example.com", "password")
    config.push_token = "first"
    assert (await _login_body(config))["deviceId"] == "first###europecar"
    config.push_token = "second"
    assert (await _login_body(config))["deviceId"] == "second###europecar"
    config.push_token = None
    assert (await _login_body(config))["deviceType"] == "0"


@pytest.mark.asyncio
async def test_australian_region_logs_in_with_the_au_apps_id() -> None:
    # Captured from the AU/NZ app's own login (Dec 2026): ``###au``.
    config = SaicApiConfiguration.mg_au(
        "user@example.com", "password", push_token="abc:APA91xyz"
    )
    body = await _login_body(config)
    assert body["deviceId"] == "abc:APA91xyz###au"
    assert body["deviceType"] == "1"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("preset", "app_id"),
    [
        (SaicApiConfiguration.mg_tr, "turkey"),
        (SaicApiConfiguration.mg_br, "sacar"),
        (SaicApiConfiguration.mg_il, "israel"),
    ],
)
async def test_other_regions_log_in_with_their_own_apps_id(
    preset: Callable[..., SaicApiConfiguration], app_id: str
) -> None:
    # Each captured from that region's own Android app (Dec 2026).
    config = preset("user@example.com", "password", push_token="abc:APA91xyz")
    body = await _login_body(config)
    assert body["deviceId"] == f"abc:APA91xyz###{app_id}"
    assert body["deviceType"] == "1"


@pytest.mark.asyncio
async def test_an_explicit_app_id_overrides_the_preset() -> None:
    config = SaicApiConfiguration.mg_au(
        "user@example.com",
        "password",
        push_token="abc:APA91xyz",
        push_device_app_id="europecar",
    )
    assert (await _login_body(config))["deviceId"] == "abc:APA91xyz###europecar"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "preset",
    [
        SaicApiConfiguration,
        SaicApiConfiguration.maxus_eu,
    ],
)
async def test_apps_with_no_known_app_id_need_an_explicit_one(
    preset: Callable[..., SaicApiConfiguration],
) -> None:
    config = preset("user@example.com", "password", push_token="t")
    with pytest.raises(SaicApiException, match="push_device_app_id is not"):
        await _login_body(config)
    config.push_device_app_id = "custom"
    assert (await _login_body(config))["deviceId"] == "t###custom"


def test_an_app_id_with_the_separator_is_rejected() -> None:
    with pytest.raises(ValueError, match="must not contain '#'"):
        SaicApiConfiguration("user@example.com", "password", push_device_app_id="#a")
    config = SaicApiConfiguration("user@example.com", "password")
    with pytest.raises(ValueError, match="must not contain '#'"):
        config.push_device_app_id = "#a"
