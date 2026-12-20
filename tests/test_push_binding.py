"""Which suffix a push token is sent with at login (push_binding)."""

from __future__ import annotations

import pytest

from saic_ismart_client_ng import push_binding
from saic_ismart_client_ng.push_binding import push_device_id_suffix


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, "europecar"),
        ("", "europecar"),
        ("   ", "europecar"),
        ("aucar", "aucar"),
        (" au car ", "aucar"),
        ("###aucar", "europecar"),
    ],
)
def test_cleaned(value: str | None, expected: str) -> None:
    assert push_device_id_suffix(value) == expected


@pytest.mark.parametrize(
    ("region", "expected"),
    [
        ("au", "au"),
        ("AU", "au"),
        (" au ", "au"),
        ("eu", "europecar"),
        ("br", "europecar"),
        (None, "europecar"),
    ],
)
def test_region_default_when_not_set(region: str | None, expected: str) -> None:
    assert push_device_id_suffix(None, region) == expected
    assert push_device_id_suffix("  ", region) == expected
    assert push_device_id_suffix("#bad", region) == expected


def test_explicit_value_beats_region() -> None:
    assert push_device_id_suffix("aucar", "au") == "aucar"


def test_a_tenants_own_suffix_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(
        push_binding.TENANT_DEVICE_ID_SUFFIXES, ("590224", "eu"), "maxuscar"
    )
    assert push_device_id_suffix(None, "eu", "590224") == "maxuscar"
    assert push_device_id_suffix(None, "eu", "459771") == "europecar"
    assert push_device_id_suffix(None, "eu") == "europecar"
    assert push_device_id_suffix("forced", "eu", "590224") == "forced"
