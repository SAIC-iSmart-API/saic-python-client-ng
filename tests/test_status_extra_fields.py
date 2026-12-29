"""Status fields seen in replies whose meaning isn't confirmed yet."""

from __future__ import annotations

import dacite

from saic_ismart_client_ng.api.vehicle import VehicleStatusResp

# From an MG S6 EV and an MG HS Super Hybrid: these come back as -128 (none).
STATUS = {
    "basicVehicleStatus": {
        "lockStatus": 1,
        "elecRangeDspMode": -128,
        "elecRangeStdA": -128,
        "elecRangeStdB": -128,
        "rearLeftOSTyrePressure": -128,
        "rearRightOSTyrePressure": -128,
    },
    "statusTime": 1797705333,
}


def test_the_fields_are_kept() -> None:
    status = dacite.from_dict(VehicleStatusResp, STATUS)
    basic = status.basicVehicleStatus
    assert basic is not None
    assert basic.elecRangeDspMode == -128
    assert basic.elecRangeStdA == -128
    assert basic.elecRangeStdB == -128
    assert basic.rearLeftOSTyrePressure == -128
    assert basic.rearRightOSTyrePressure == -128


def test_they_are_optional() -> None:
    status = dacite.from_dict(VehicleStatusResp, {"basicVehicleStatus": {}})
    basic = status.basicVehicleStatus
    assert basic is not None
    assert basic.elecRangeDspMode is None
    assert basic.rearLeftOSTyrePressure is None
