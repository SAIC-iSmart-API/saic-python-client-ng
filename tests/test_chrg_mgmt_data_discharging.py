from __future__ import annotations

import unittest

import dacite

from saic_ismart_client_ng.api.vehicle_charging import ChrgMgmtDataResp
from saic_ismart_client_ng.api.vehicle_charging.schema import (
    BmsChargingStatusCode,
    ChrgMgmtData,
)


class TestChrgMgmtDataDischarging(unittest.TestCase):
    def test_discharging_reading(self) -> None:
        # Taken on an MG4 while it was powering a load through a V2L adapter
        data = ChrgMgmtData(
            bmsChrgSts=13,
            disChrgngRmnngTime=239,
            disChrgngRmnngTimeV=0,
        )
        assert data.bms_charging_status == BmsChargingStatusCode.V2X_DISCHARGING
        assert data.is_discharging
        assert not data.is_bms_charging
        assert data.remaining_discharge_minutes == 239

    def test_charging_reading_has_no_discharge_time(self) -> None:
        # The same car on an AC charger: the time is a filler, flagged not valid
        data = ChrgMgmtData(
            bmsChrgSts=1,
            disChrgngRmnngTime=1023,
            disChrgngRmnngTimeV=1,
        )
        assert not data.is_discharging
        assert data.remaining_discharge_minutes is None

    def test_not_discharging_even_if_time_is_flagged_valid(self) -> None:
        for status in (0, 1, 3, 8, 10, 12, 14, None):
            with self.subTest(status=status):
                data = ChrgMgmtData(
                    bmsChrgSts=status,
                    disChrgngRmnngTime=120,
                    disChrgngRmnngTimeV=0,
                )
                assert not data.is_discharging
                assert data.remaining_discharge_minutes is None

    def test_discharging_with_time_not_valid(self) -> None:
        data = ChrgMgmtData(
            bmsChrgSts=13,
            disChrgngRmnngTime=1023,
            disChrgngRmnngTimeV=1,
        )
        assert data.is_discharging
        assert data.remaining_discharge_minutes is None

    def test_discharging_with_time_missing(self) -> None:
        data = ChrgMgmtData(bmsChrgSts=13)
        assert data.is_discharging
        assert data.remaining_discharge_minutes is None

    def test_discharging_without_valid_flag(self) -> None:
        data = ChrgMgmtData(bmsChrgSts=13, disChrgngRmnngTime=102)
        assert data.remaining_discharge_minutes == 102

    def test_empty_reading(self) -> None:
        data = ChrgMgmtData()
        assert not data.is_discharging
        assert data.remaining_discharge_minutes is None

    def test_decoded_from_json(self) -> None:
        resp = dacite.from_dict(
            ChrgMgmtDataResp,
            {
                "chrgMgmtData": {
                    "bmsChrgSts": 13,
                    "disChrgngRmnngTime": 153,
                    "disChrgngRmnngTimeV": 0,
                }
            },
        )
        assert resp.chrgMgmtData is not None
        assert resp.chrgMgmtData.is_discharging
        assert resp.chrgMgmtData.remaining_discharge_minutes == 153
