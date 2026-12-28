"""Which suffix a push token is sent with at login (push_binding)."""

from __future__ import annotations

import pytest

from saic_ismart_client_ng.exceptions import SaicApiException
from saic_ismart_client_ng.push_binding import (
    MG_TENANT_ID,
    clean_push_device_suffix,
    push_device_id_suffix,
)

MAXUS_TENANT_ID = "590224"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, None),
        ("", None),
        ("   ", None),
        ("aucar", "aucar"),
        (" au car ", "aucar"),
    ],
)
def test_cleaned(value: str | None, expected: str | None) -> None:
    assert clean_push_device_suffix(value) == expected


@pytest.mark.parametrize("value", ["#", "###aucar", "au#car"])
def test_the_separator_is_rejected(value: str) -> None:
    with pytest.raises(ValueError, match="must not contain '#'"):
        clean_push_device_suffix(value)


@pytest.mark.parametrize(
    ("region", "expected"),
    [("au", "au"), ("AU", "au"), (" au ", "au"), ("eu", "europecar")],
)
def test_known_region_when_not_set(region: str, expected: str) -> None:
    assert push_device_id_suffix(None, region, MG_TENANT_ID) == expected
    assert push_device_id_suffix("  ", region, MG_TENANT_ID) == expected


@pytest.mark.parametrize(
    ("region", "tenant_id"),
    [
        ("br", MG_TENANT_ID),
        ("tr", MG_TENANT_ID),
        ("", MG_TENANT_ID),
        ("eu", MAXUS_TENANT_ID),
    ],
)
def test_unknown_app_needs_an_explicit_suffix(region: str, tenant_id: str) -> None:
    with pytest.raises(SaicApiException, match="Set push_device_suffix"):
        push_device_id_suffix(None, region, tenant_id)
    assert push_device_id_suffix("custom", region, tenant_id) == "custom"


def test_explicit_value_beats_region() -> None:
    assert push_device_id_suffix("aucar", "au", MG_TENANT_ID) == "aucar"
