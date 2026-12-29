from __future__ import annotations

import base64
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any, ClassVar

from saic_ismart_client_ng.api.serialization_utils import decode_bytes

if TYPE_CHECKING:
    from saic_ismart_client_ng.api.schema import GpsPosition


@dataclass
class VehicleModelConfiguration:
    itemCode: str | None = None
    itemName: str | None = None
    itemValue: str | None = None


@dataclass
class SubAccount:
    authorizationCardType: int | None = None
    btKeyStatus: int | None = None
    locationAuthorization: int | None = None
    modelName: str | None = None
    operationType: int | None = None
    status: int | None = None
    subaccountId: int | None = None
    subscriberId: int | None = None
    userAccount: str | None = None
    userName: str | None = None
    validityEndTime: int | None = None
    validityStartTime: int | None = None
    vin: str | None = None


@dataclass
class VinInfo:
    bindTime: int | None = None
    brandName: str | None = None
    colorName: str | None = None
    isActivate: bool | None = None
    isCurrentVehicle: bool | None = None
    isSubaccount: bool | None = None
    modelName: str | None = None
    modelYear: str | None = None
    name: str | None = None
    series: str | None = None
    vin: str | None = None
    subAccountList: list[SubAccount] = field(default_factory=list)
    vehicleModelConfiguration: list[VehicleModelConfiguration] = field(
        default_factory=list
    )


@dataclass
class VehicleListResp:
    vinList: list[VinInfo] = field(default_factory=list)


@dataclass
class BasicVehicleStatus:
    batteryVoltage: int | None = None
    bonnetStatus: int | None = None
    bootStatus: int | None = None
    canBusActive: int | None = None
    clstrDspdFuelLvlSgmt: int | None = None
    currentJourneyId: int | None = None
    currentJourneyDistance: int | None = None
    dippedBeamStatus: int | None = None
    driverDoor: int | None = None
    driverWindow: int | None = None
    # Seen in MG S6 EV responses (value -128, i.e. not reported) with no
    # confirmed meaning yet. Kept so they show up in logs if a car ever
    # reports real values. Treat -128 as "no value".
    elecRangeDspMode: int | None = None
    elecRangeStdA: int | None = None
    elecRangeStdB: int | None = None
    engineStatus: int | None = None
    extendedData1: int | None = None
    extendedData2: int | None = None
    exteriorTemperature: int | None = None
    frontLeftSeatHeatLevel: int | None = None
    frontLeftSeatVentLevel: int | None = None
    frontLeftTyrePressure: int | None = None
    frontRightSeatHeatLevel: int | None = None
    frontRightSeatVentLevel: int | None = None
    frontRightTyrePressure: int | None = None
    fuelLevelPrc: int | None = None
    fuelRange: int | None = None
    fuelRangeElec: int | None = None
    handBrake: int | None = None
    interiorTemperature: int | None = None
    lastKeySeen: int | None = None
    lockStatus: int | None = None
    mainBeamStatus: int | None = None
    mileage: int | None = None
    passengerDoor: int | None = None
    passengerWindow: int | None = None
    powerMode: int | None = None
    rearLeftDoor: int | None = None
    rearLeftOSTyrePressure: int | None = None  # meaning unconfirmed; -128 = none
    rearLeftTyrePressure: int | None = None
    rearLeftWindow: int | None = None
    rearRightDoor: int | None = None
    rearRightOSTyrePressure: int | None = None  # meaning unconfirmed; -128 = none
    rearRightTyrePressure: int | None = None
    rearRightWindow: int | None = None
    remoteClimateStatus: int | None = None
    rmtHtdRrWndSt: int | None = None
    # Rear (second row) heated seats. Reported by the car whatever turned them
    # on (app, remote command or the in-car buttons). The iSmart app and the
    # car only offer on/off for the rear: 0 = off, non-zero = on.
    secondRowLeftSeatHeatLevel: int | None = None
    secondRowLeftSeatVentLevel: int | None = None
    secondRowRightSeatHeatLevel: int | None = None
    secondRowRightSeatVentLevel: int | None = None
    sideLightStatus: int | None = None
    steeringHeatLevel: int | None = None
    steeringWheelHeatFailureReason: int | None = None
    sunroofStatus: int | None = None
    timeOfLastCANBUSActivity: int | None = None
    vehElecRngDsp: int | None = None
    vehicleAlarmStatus: int | None = None
    wheelTyreMonitorStatus: int | None = None

    @property
    def is_parked(self) -> bool:
        return self.engineStatus != 1 or self.handBrake == 1

    @property
    def is_engine_running(self) -> bool:
        return self.engineStatus == 1


@dataclass
class ExtendedVehicleStatus:
    alertDataSum: list[Any] = field(default_factory=list)


@dataclass
class VehicleStatusResp:
    # pylint: disable=import-outside-toplevel
    from saic_ismart_client_ng.api.schema import GpsPosition  # noqa: PLC0415

    basicVehicleStatus: BasicVehicleStatus | None = None
    extendedVehicleStatus: ExtendedVehicleStatus | None = None
    gpsPosition: GpsPosition | None = None
    statusTime: int | None = None


@dataclass
class VehicleStatusCacheResp:
    """Reply of /vehicle/status/cache: the last status SAIC stored for the car.

    Only a subset of basicVehicleStatus is populated, there is no
    extendedVehicleStatus and gpsPosition has no speed or heading.
    """

    # pylint: disable=import-outside-toplevel
    from saic_ismart_client_ng.api.schema import GpsPosition  # noqa: PLC0415

    basicVehicleStatus: BasicVehicleStatus | None = None
    gpsPosition: GpsPosition | None = None
    # When SAIC last heard from the car (epoch seconds)
    statusTime: int | None = None
    # SAIC's own flag. Reported to stay at 1 even while the car sleeps, so it
    # does not tell whether the car is awake
    onlineStatus: int | None = None
    # The reply's ``data`` exactly as SAIC sent it, including any field this
    # library doesn't know about yet (the typed fields above drop those).
    # Filled in by the API client; see ``KEEPS_RAW_DATA``.
    raw_data: dict[str, Any] | None = field(default=None, repr=False)

    KEEPS_RAW_DATA: ClassVar[bool] = True


class RvcParamsId(Enum):
    FIND_MY_CAR_ENABLE = 1
    FIND_MY_CAR_HORN = 2
    FIND_MY_CAR_LIGHTS = 3
    UNK_4 = 4
    UNK_5 = 5
    UNK_6 = 6
    LOCK_ID = 7
    WINDOW_SUNROOF = 8
    # The door windows follow the status model (driverWindow, passengerWindow,
    # rearLeftWindow, rearRightWindow). The front pair is named by role, the
    # rear pair by side. The WINDOW_2/3/4 names are the original ones, kept as
    # aliases.
    WINDOW_DRIVER = 9
    WINDOW_PASSENGER = 10
    WINDOW_REAR_LEFT = 11
    WINDOW_REAR_RIGHT = 12
    WINDOW_2 = 10  # noqa: PIE796 - alias of WINDOW_PASSENGER
    WINDOW_3 = 11  # noqa: PIE796 - alias of WINDOW_REAR_LEFT
    WINDOW_4 = 12  # noqa: PIE796 - alias of WINDOW_REAR_RIGHT
    WINDOW_OPEN_CLOSE = 13
    # Heated seats are addressed by PHYSICAL side, not driver/passenger:
    # 17 is the front-left seat and 18 the front-right on both left- and
    # right-hand drive cars (confirmed on a right-hand drive MG S6 EV, where
    # the app's front-left seat sends 17). The DRIVER/PASSENGER names are the
    # original ones, kept as aliases; they're only right for left-hand drive.
    HEATED_SEAT_FRONT_LEFT = 17
    HEATED_SEAT_FRONT_RIGHT = 18
    HEATED_SEAT_DRIVER = 17  # noqa: PIE796 - alias of HEATED_SEAT_FRONT_LEFT
    HEATED_SEAT_PASSENGER = 18  # noqa: PIE796 - alias of HEATED_SEAT_FRONT_RIGHT
    FAN_SPEED = 19
    TEMPERATURE = 20
    AC_ON_OFF = 22
    REMOTE_HEAT_REAR_WINDOW = 23
    HEATED_STEERING_WHEEL = 24
    HEATED_SEAT_REAR_LEFT = 25
    HEATED_SEAT_REAR_RIGHT = 26
    # Ventilated seats, addressed by physical side like the heated seats.
    SEAT_VENTILATION_FRONT_LEFT = 27
    SEAT_VENTILATION_FRONT_RIGHT = 28
    SEAT_VENTILATION_REAR_LEFT = 29
    SEAT_VENTILATION_REAR_RIGHT = 30
    TAILGATE = 31
    PARAMS_MAX = 0xFF


@dataclass
class RvcParams:
    paramId: int
    paramValue: str

    def __init__(self, param_id: RvcParamsId, param_value: bytes) -> None:
        self.paramId = param_id.value
        self.paramValue = base64.b64encode(param_value).decode("utf-8")


class RvcReqType(Enum):
    FIND_MY_CAR = "0"
    CLOSE_LOCKS = "1"
    OPEN_LOCKS = "2"
    WINDOWS = "3"
    KEY_MANAGEMENT = "4"
    HEATED_SEATS = "5"
    CLIMATE = "6"
    AIR_CLEAN = "7"
    HEATED_STEERING_WHEEL = "8"
    TAILGATE = "9"
    ENGINE_CONTROL = "17"
    REMOTE_REFRESH = "18"
    REMOTE_IMMOBILIZER = "19"
    VENTILATED_SEATS = "22"
    REMOTE_HEAT_REAR_WINDOW = "32"
    MAX_VALUE = "597"


@dataclass
class VehicleControlReq:
    rvcParams: list[RvcParams] | None
    rvcReqType: str | int | None
    vin: str

    def __init__(
        self, rvc_params: list[RvcParams] | None, rvc_req_type: RvcReqType, vin: str
    ) -> None:
        self.rvcParams = rvc_params
        self.rvcReqType = rvc_req_type.value
        self.vin = vin

    @property
    def rvc_req_type_decoded(self) -> bytes | None:
        return decode_bytes(input_value=self.rvcReqType, field_name="rvcReqType")


@dataclass
class VehicleControlResp:
    # pylint: disable=import-outside-toplevel
    from saic_ismart_client_ng.api.schema import GpsPosition  # noqa: PLC0415

    basicVehicleStatus: BasicVehicleStatus | None = None
    failureType: int | None = None
    gpsPosition: GpsPosition | None = None
    rvcReqSts: str | int | None = None
    rvcReqType: str | int | None = None

    @property
    def rvc_req_sts_decoded(self) -> bytes | None:
        return decode_bytes(input_value=self.rvcReqSts, field_name="rvcReqSts")

    @property
    def rvc_req_type_decoded(self) -> bytes | None:
        return decode_bytes(input_value=self.rvcReqType, field_name="rvcReqType")
