"""How a push registration is presented to SAIC at login.

With ``SaicApiConfiguration.push_token`` set, login sends the token the way the
regional Android app does, so SAIC delivers real-time pushes (FCM) to it.
Needs no push dependency: getting and listening on the token is up to the
caller.
"""

from __future__ import annotations

from saic_ismart_client_ng.exceptions import SaicApiException

PUSH_DEVICE_TYPE = "1"

# The MG tenant (SaicApiConfiguration's default). Another brand's app on the
# same region, e.g. MAXUS Europe (tenant 590224, region "eu"), is a different
# app, so apps are looked up by tenant as well as region.
MG_TENANT_ID = "459771"

# The real Android apps log in with ``deviceId=<fcm token>###<suffix>`` and
# ``deviceType=1`` (the iOS app uses 0). SAIC binds push delivery to whichever
# session logged in last with such a deviceId. Each regional app has its own
# suffix, keyed here by (tenant id, region code). Only add values captured from
# the app's login request:
#   EU app (com.saicmotor.iov.europe): ``europecar`` (Nov 2026)
#   AU/NZ app (com.saicmotor.iov.au 2.2.9): ``au`` (Dec 2026; pushes confirmed)
PUSH_DEVICE_ID_SUFFIXES: dict[tuple[str, str], str] = {
    (MG_TENANT_ID, "eu"): "europecar",
    (MG_TENANT_ID, "au"): "au",
}


def clean_push_device_suffix(suffix: str | None) -> str | None:
    """Drop spaces from an explicit suffix; None if nothing is left.

    Raises ValueError if it contains ``#``, which separates it from the token.
    """
    value = "".join((suffix or "").split())
    if "#" in value:
        msg = f"push_device_suffix must not contain '#': {suffix!r}"
        raise ValueError(msg)
    return value or None


def push_device_id_suffix(suffix: str | None, region: str, tenant_id: str) -> str:
    """Return the deviceId suffix to log in with.

    ``suffix`` if set (an explicit override), otherwise the one the app for this
    tenant and region sends. Raises SaicApiException if that isn't known, rather
    than guessing: pushes would silently never arrive.
    """
    if value := clean_push_device_suffix(suffix):
        return value
    key = (tenant_id.strip(), region.strip().lower())
    if key not in PUSH_DEVICE_ID_SUFFIXES:
        msg = (
            f"No push device suffix is known for region {region!r} and tenant "
            f"{tenant_id!r}. Set push_device_suffix to use a push token here."
        )
        raise SaicApiException(msg)
    return PUSH_DEVICE_ID_SUFFIXES[key]
