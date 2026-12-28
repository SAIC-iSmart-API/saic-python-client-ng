"""Replies that keep SAIC's own data next to the typed fields (raw_data)."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest

from saic_ismart_client_ng.api.base import AbstractSaicApi
from saic_ismart_client_ng.api.schema import LoginResp
from saic_ismart_client_ng.api.vehicle import VehicleStatusCacheResp

DATA = {
    "basicVehicleStatus": {
        "lockStatus": 1,
        "extendedData1": 63,
        "aFieldNobodyHasSeenYet": 42,
    },
    "gpsPosition": {"wayPoint": {"position": {}}},
    "statusTime": 1792774872,
    "onlineStatus": 1,
    "aTopLevelNewField": "x",
}


async def _deserialize(body: dict[str, Any], data_class: type) -> Any:
    api = AbstractSaicApi.__new__(AbstractSaicApi)
    request = httpx.Request("GET", "https://example.invalid/vehicle/status/cache")
    response = httpx.Response(200, content=json.dumps(body).encode(), request=request)
    deserialize = api._AbstractSaicApi__deserialize  # type: ignore[attr-defined]
    return await deserialize(request, response, data_class, False)


@pytest.mark.asyncio
async def test_cached_status_keeps_fields_the_library_does_not_know() -> None:
    result = await _deserialize({"code": 0, "data": DATA}, VehicleStatusCacheResp)

    # Typed fields as usual.
    assert result.basicVehicleStatus.lockStatus == 1
    assert result.statusTime == 1792774872
    # The reply as SAIC sent it, unknown fields included.
    assert result.raw_data == DATA
    assert result.raw_data["basicVehicleStatus"]["aFieldNobodyHasSeenYet"] == 42
    assert result.raw_data["aTopLevelNewField"] == "x"


@pytest.mark.asyncio
async def test_other_replies_are_unchanged() -> None:
    body = {"code": 0, "data": {"access_token": "t", "expires_in": 3600}}
    result = await _deserialize(body, LoginResp)
    assert not hasattr(result, "raw_data")


def test_raw_data_is_not_in_the_repr() -> None:
    reply = VehicleStatusCacheResp(statusTime=1, raw_data={"secret": "lots"})
    assert "lots" not in repr(reply)
