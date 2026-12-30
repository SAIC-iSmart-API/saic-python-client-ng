from __future__ import annotations

from typing import Any

MG_EU_BASE_URI = "https://gateway-mg-eu.soimt.com/api.app/v1/"
MG_AU_BASE_URI = "https://gateway-mg-au.soimt.com/api.app/v1/"
MG_TR_BASE_URI = "https://gateway-mg-tr.soimt.com/api.app/v1/"
MG_BR_BASE_URI = "https://gateway-mg-br.soimt.com/api.app/v1/"
MG_IL_BASE_URI = "https://gateway-mg-il.soimt.com/api.app/v1/"
MAXUS_EU_BASE_URI = "https://gateway-maxus-eu.soimt.com/api.app/v1/"
MAXUS_EU_TENANT_ID = "590224"
MAXUS_EU_DEVICE_APP_ID = "com.saicmaxus.ismarteu"
# What the regional Android apps send after ``###`` in the deviceId at login,
# captured from each app's own login
MG_EU_PUSH_DEVICE_APP_ID = "europecar"  # com.saicmotor.iov.europe
MG_AU_PUSH_DEVICE_APP_ID = "au"  # com.saicmotor.iov.au
MG_TR_PUSH_DEVICE_APP_ID = "turkey"  # com.mgismart.turkeyapp
MG_BR_PUSH_DEVICE_APP_ID = "sacar"  # com.saicmotor.iov.sa
MG_IL_PUSH_DEVICE_APP_ID = "israel"  # com.mgismart.israel
MAXUS_EU_PUSH_DEVICE_APP_ID = "maxuscar"  # com.saicmaxus.ismarteu


class SaicApiConfiguration:
    # pylint: disable=too-many-positional-arguments
    def __init__(
        self,
        username: str,
        password: str,
        username_is_email: bool = True,
        phone_country_code: str | None = None,
        base_uri: str = MG_EU_BASE_URI,
        tenant_id: str = "459771",
        region: str = "eu",
        sms_delivery_delay: float = 3.0,
        read_timeout: float = 5.0,
        device_app_id: str = "com.saicmotor.europecar",
        *,
        push_token: str | None = None,
        push_device_app_id: str | None = None,
    ) -> None:
        self.__username = username
        self.__password = password
        self.__username_is_email = username_is_email
        self.__phone_country_code = phone_country_code
        self.__base_uri = base_uri
        self.__tenant_id = tenant_id
        self.__region = region
        self.__sms_delivery_delay = sms_delivery_delay
        self.__read_timeout = read_timeout
        self.__device_app_id = device_app_id
        self.push_token = push_token
        self.push_device_app_id = push_device_app_id

    @classmethod
    def mg_eu(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Europe (the defaults, plus the push app id)."""
        kwargs.setdefault("base_uri", MG_EU_BASE_URI)
        kwargs.setdefault("region", "eu")
        kwargs.setdefault("push_device_app_id", MG_EU_PUSH_DEVICE_APP_ID)
        return cls(username, password, **kwargs)

    @classmethod
    def mg_au(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Australia and New Zealand."""
        kwargs.setdefault("base_uri", MG_AU_BASE_URI)
        kwargs.setdefault("region", "au")
        kwargs.setdefault("push_device_app_id", MG_AU_PUSH_DEVICE_APP_ID)
        return cls(username, password, **kwargs)

    @classmethod
    def mg_tr(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Türkiye."""
        kwargs.setdefault("base_uri", MG_TR_BASE_URI)
        kwargs.setdefault("region", "tr")
        kwargs.setdefault("push_device_app_id", MG_TR_PUSH_DEVICE_APP_ID)
        return cls(username, password, **kwargs)

    @classmethod
    def mg_br(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Brazil (the "MG i-SMART LATAM" app)."""
        kwargs.setdefault("base_uri", MG_BR_BASE_URI)
        kwargs.setdefault("region", "br")
        kwargs.setdefault("push_device_app_id", MG_BR_PUSH_DEVICE_APP_ID)
        return cls(username, password, **kwargs)

    @classmethod
    def mg_il(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Israel."""
        kwargs.setdefault("base_uri", MG_IL_BASE_URI)
        kwargs.setdefault("region", "il")
        kwargs.setdefault("push_device_app_id", MG_IL_PUSH_DEVICE_APP_ID)
        return cls(username, password, **kwargs)

    @classmethod
    def maxus_eu(
        cls,
        username: str,
        password: str,
        **kwargs: Any,
    ) -> SaicApiConfiguration:
        """Build the configuration for the MAXUS Europe app (com.saicmaxus.ismarteu).

        base_uri, tenant_id and the app id (the deviceId suffix) are confirmed by a
        live traffic capture. The app does not send a REGION header on login, so
        the region keeps the MG EU default.
        """
        kwargs.setdefault("base_uri", MAXUS_EU_BASE_URI)
        kwargs.setdefault("tenant_id", MAXUS_EU_TENANT_ID)
        kwargs.setdefault("device_app_id", MAXUS_EU_DEVICE_APP_ID)
        kwargs.setdefault("push_device_app_id", MAXUS_EU_PUSH_DEVICE_APP_ID)
        return cls(username, password, **kwargs)

    @property
    def username(self) -> str:
        return self.__username

    @property
    def password(self) -> str:
        return self.__password

    @property
    def username_is_email(self) -> bool:
        return self.__username_is_email

    @property
    def phone_country_code(self) -> str | None:
        return self.__phone_country_code

    @property
    def base_uri(self) -> str:
        return self.__base_uri

    @property
    def tenant_id(self) -> str:
        return self.__tenant_id

    @property
    def region(self) -> str:
        return self.__region

    @property
    def sms_delivery_delay(self) -> float:
        return self.__sms_delivery_delay

    @property
    def read_timeout(self) -> float:
        return self.__read_timeout

    @property
    def device_app_id(self) -> str:
        return self.__device_app_id

    @property
    def push_token(self) -> str | None:
        """An FCM registration token to bind to the session at login.

        When set, login presents it the way the Android app does, so SAIC
        delivers real-time pushes to that registration. It can be changed at
        any time; the next login uses it. It needs ``push_device_app_id``.
        """
        return self.__push_token

    @push_token.setter
    def push_token(self, value: str | None) -> None:
        self.__push_token = value or None

    @property
    def push_device_app_id(self) -> str | None:
        """The app id sent at login with a push token, instead of device_app_id.

        Set by the presets whose app's value is known.
        """
        return self.__push_device_app_id

    @push_device_app_id.setter
    def push_device_app_id(self, value: str | None) -> None:
        if value and "#" in value:
            msg = f"push_device_app_id must not contain '#': {value!r}"
            raise ValueError(msg)
        self.__push_device_app_id = value or None
