from enum import Enum, IntEnum
from typing import Any


class MeterType(IntEnum):
    UNKNOWN = 0x00
    ELECTRIC_METER = 0x01
    GAZ_METER = 0x02
    WATER_METER = 0x03
    HEATING = 0x04
    COOLING = 0x05
    RESERVED = 0x6


class MeterRateType(IntEnum):
    UNSPECIFIED = 0x00
    IMPORT = 0x01
    EXPORT = 0x02
    RESERVED = 0x03


class ZWaveMultilevelSensorScale(Enum):
    TEMPERATURE_CELSIUS = "temperature_celsius"
    TEMPERATURE_FAHRENHEIT = "temperature_fahrenheit"
    RELATIVE_HUMIDITY = "relative_humidity"
    WIND_DIRECTION = "wind_direction"
    BAROMETRIC_PRESSURE = "barometric_pressure"
    DEW_POINT = "dew_point"
    RAIN_RATE = "rain_rate"
    TIDE_LEVEL = "tide_level"
    WEIGHT = "weight"
    VOLTS = "volts"
    AMPS = "amps"
    WATTS = "watts"
    DISTANCE = "distance"
    ANGLE_POSITION = "angle_position"
    ROTATION = "rotation"
    WATER_TEMPERATURE_CELSIUS = "water_temperature_celsius"
    WATER_TEMPERATURE_FAHRENHEIT = "water_temperature_fahrenheit"
    LUMINOSITY_LUX = "luminosity_lux"
    UNKNOWN = "unknown"


class ZWaveUnknownMeterScale(IntEnum):
    UNKNOWN = 0


class ZWaveElectricMeterScale(IntEnum):
    KWH = 0
    KVAH = 1
    WATTS = 2
    PULSE_COUNT = 3
    VOLTS = 4
    AMPS = 5
    POWER_FACTOR = 6
    KVAR = 7
    KVARH = 8


class ZWaveGasMeterScale(IntEnum):
    CUBIC_METERS = 0
    CUBIC_FEET = 1
    PULSE_COUNT = 3


class ZWaveWaterMeterScale(IntEnum):
    CUBIC_METERS = 0
    CUBIC_FEET = 1
    US_GALLONS = 2
    PULSE_COUNT = 3


class ZWaveThermalMeterScale(IntEnum):
    KWH = 0
    PULSE_COUNT = 3


class ThermostatMode(IntEnum):
    OFF = 0x00
    HEAT = 0x01
    COOL = 0x02
    AUTO = 0x03
    AUX_HEAT = 0x04
    RESUME = 0x05
    FAN_ONLY = 0x06
    FURNACE = 0x07
    DRY_AIR = 0x08
    MOIST_AIR = 0x09
    AUTO_CHANGEOVER = 0x0A
    ENERGY_SAVE_HEAT = 0x0B
    ENERGY_SAVE_COOL = 0x0C
    AWAY = 0x0F


BITMASK_SUPPORTED_THERMOSTAT_MODE = {
    0: ThermostatMode.OFF,
    1: ThermostatMode.HEAT,
    2: ThermostatMode.COOL,
    3: ThermostatMode.AUTO,
    4: ThermostatMode.AUX_HEAT,
    5: ThermostatMode.RESUME,
    6: ThermostatMode.FAN_ONLY,
    7: ThermostatMode.FURNACE,
}


class ThermostatOperatingState(IntEnum):
    IDLE = 0x00
    HEATING = 0x01
    COOLING = 0x02
    FAN_ONLY = 0x03
    PENDING_HEAT = 0x04
    PENDING_COOL = 0x05
    VENT_ECONOMIZER = 0x06
    AUXILIARY_HEATING = 0x07
    SECOND_STAGE_HEATING = 0x08
    SECOND_STAGE_COOLING = 0x09
    SECOND_STAGE_AUXILIARY_HEATING = 0x0A
    THIRD_STAGE_HEATING = 0x0B


class ThermostatSetpointMode(IntEnum):
    HEATING = 0x01
    COOLING = 0x02
    FURNACE = 0x03
    DRY_AIR = 0x04
    MOIST_AIR = 0x05
    AUTO_CHANGEOVER = 0x06
    ECO_HEATING = 0x07
    ECO_COOLING = 0x08
    AWAY_HEATING = 0x09
    AWAY_COOLING = 0x10


BITMASK_SUPPORTED_THERMOSTAT_SETPOINT_MODE = {
    0: ThermostatSetpointMode.HEATING,
    1: ThermostatSetpointMode.COOLING,
    2: ThermostatSetpointMode.FURNACE,
    3: ThermostatSetpointMode.DRY_AIR,
    4: ThermostatSetpointMode.MOIST_AIR,
    5: ThermostatSetpointMode.AUTO_CHANGEOVER,
    6: ThermostatSetpointMode.ECO_HEATING,
    7: ThermostatSetpointMode.ECO_COOLING,
    8: ThermostatSetpointMode.AWAY_HEATING,
    9: ThermostatSetpointMode.AWAY_COOLING,
}


class ThermostatFanMode(IntEnum):
    AUTO_LOW = 0x00
    LOW = 0x01
    AUTO_HIGH = 0x02
    HIGH = 0x03
    AUTO_MEDIUM = 0x04
    MEDIUM = 0x05
    CIRCULATION = 0x06
    HUMIDITY_CIRCULATION = 0x07
    LEFT_RIGHT = 0x08
    UP_DOWN = 0x09
    QUIET = 0x0A
    EXTERNAL_CIRCULATION = 0x0800


BITMASK_SUPPORTED_THERMOSTAT_FAN_MODE = {
    0: ThermostatFanMode.AUTO_LOW,
    1: ThermostatFanMode.LOW,
    2: ThermostatFanMode.AUTO_HIGH,
    3: ThermostatFanMode.HIGH,
    4: ThermostatFanMode.AUTO_MEDIUM,
    5: ThermostatFanMode.MEDIUM,
    6: ThermostatFanMode.CIRCULATION,
    7: ThermostatFanMode.HUMIDITY_CIRCULATION,
}


class ZwaveCommandClass(IntEnum):
    Basic = 0x20
    SwitchBinary = 0x25
    SwitchMultilevel = 0x26
    SceneActivation = 0x2B
    SceneActuatorConf = 0x2C
    SensorMultiLevel = 0x31
    Meter = 0x32
    SwitchColor = 0x33
    MeterTableMonitor = 0x3D
    ThermostatMode = 0x40
    ThermostatOperatingState = 0x42
    ThermostatSetPoint = 0x43
    ThermostatFanMode = 0x44
    ThermostatFanState = 0x45
    ClimateControlSchedule = 0x46
    DoorLockLogging = 0x4C
    ScheduleEntryLock = 0x4E
    DeviceResetLocally = 0x5A
    CentralScene = 0x5B
    AssociationGroupInformation = 0x59
    ZWavePlusInfo = 0x5E
    MultiChannel = 0x60
    DoorLock = 0x62
    UserCode = 0x63
    BarrierOperator = 0x66
    Supervision = 0x6C
    EntryControl = 0x6F
    Configuration = 0x70
    Alarm = 0x71
    ManufacturerSpecific = 0x72
    PowerLevel = 0x73
    Protection = 0x75
    SoundSwitch = 0x79
    FirmwareUpdate = 0x7A
    Clock = 0x81
    UserCredential = 0x83
    Association = 0x85
    Version = 0x86
    Indicator = 0x87
    Time = 0x8A
    TimeParameters = 0x8B
    MultiChannelAssociation = 0x8E
    SimpleAVControl = 0x94
    Security = 0x98
    AlarmSensor = 0x9C
    SecurityS2 = 0x9F


class ZwaveCommand(IntEnum):
    SET = 0x01
    GET = 0x02


class CentralSceneKeyAttribute(IntEnum):
    KEY_PRESSED_1X = 0x00
    KEY_RELEASED = 0x01
    KEY_HELD_DOWN = 0x02
    KEY_PRESSED_2X = 0x03
    KEY_PRESSED_3X = 0x04
    KEY_PRESSED_4X = 0x05
    KEY_PRESSED_5X = 0x06


# Maps a Central Scene key attribute to a Home Assistant friendly event name.
CENTRAL_SCENE_EVENT_NAME = {
    CentralSceneKeyAttribute.KEY_PRESSED_1X: "single_tap",
    CentralSceneKeyAttribute.KEY_RELEASED: "release",
    CentralSceneKeyAttribute.KEY_HELD_DOWN: "hold",
    CentralSceneKeyAttribute.KEY_PRESSED_2X: "double_tap",
    CentralSceneKeyAttribute.KEY_PRESSED_3X: "triple_tap",
    CentralSceneKeyAttribute.KEY_PRESSED_4X: "quadruple_tap",
    CentralSceneKeyAttribute.KEY_PRESSED_5X: "quintuple_tap",
}


# Maps the panel's decoded central_scene_supported strings to a key attribute.
CENTRAL_SCENE_PANEL_KEY_ATTRIBUTE = {
    "Key Pressed 1 time": CentralSceneKeyAttribute.KEY_PRESSED_1X,
    "Key Released": CentralSceneKeyAttribute.KEY_RELEASED,
    "Key Held Down": CentralSceneKeyAttribute.KEY_HELD_DOWN,
    "Key Pressed 2 times": CentralSceneKeyAttribute.KEY_PRESSED_2X,
    "Key Pressed 3 times": CentralSceneKeyAttribute.KEY_PRESSED_3X,
    "Key Pressed 4 times": CentralSceneKeyAttribute.KEY_PRESSED_4X,
    "Key Pressed 5 times": CentralSceneKeyAttribute.KEY_PRESSED_5X,
}


class ZwaveNotificationCommand(IntEnum):
    REPORT = 0x05


class ZwaveNotificationType(IntEnum):
    SMOKE_ALARM = 0x01
    CO_ALARM = 0x02
    CO2_ALARM = 0x03
    HEAT_ALARM = 0x04
    WATER_ALARM = 0x05
    ACCESS_CONTROL = 0x06
    HOME_SECURITY = 0x07
    POWER_MANAGEMENT = 0x08
    SYSTEM = 0x09
    EMERGENCY_ALARM = 0x0A
    CLOCK = 0x0B
    APPLIANCE = 0x0C
    HOME_HEALTH = 0x0D
    SIREN = 0x0E
    WATER_VALVE = 0x0F
    WEATHER_ALARM = 0x10
    IRRIGATION = 0x11
    GAS_ALARM = 0x12
    PEST_CONTROL = 0x13
    LIGHT_SENSOR = 0x14
    WATER_QUALITY = 0x15
    HOME_MONITORING = 0x16


# Event 0x00 ("State idle") clears the event given in its first event parameter,
# or every event of the notification type when no parameter is sent.
ZWAVE_NOTIFICATION_EVENT_IDLE = 0x00

# Event 0xFE is "Unknown event/state" and carries no state information.
ZWAVE_NOTIFICATION_EVENT_UNKNOWN = 0xFE


class ZwaveHomeSecurityEvent(IntEnum):
    INTRUSION_LOCATION = 0x01
    INTRUSION = 0x02
    TAMPERING_COVER_REMOVED = 0x03
    TAMPERING_INVALID_CODE = 0x04
    GLASS_BREAKAGE_LOCATION = 0x05
    GLASS_BREAKAGE = 0x06
    MOTION_LOCATION = 0x07
    MOTION = 0x08
    TAMPERING_PRODUCT_MOVED = 0x09
    IMPACT_DETECTED = 0x0A
    MAGNETIC_FIELD_INTERFERENCE = 0x0B


class ZwaveAccessControlEvent(IntEnum):
    WINDOW_DOOR_OPEN = 0x16
    WINDOW_DOOR_CLOSED = 0x17


# Events that report one value of a single two-state variable: receiving one
# clears the others in its group (e.g. "door closed" clears "door open").
ZWAVE_NOTIFICATION_EXCLUSIVE_EVENTS: dict[int, list[set[int]]] = {
    ZwaveNotificationType.ACCESS_CONTROL: [
        {ZwaveAccessControlEvent.WINDOW_DOOR_OPEN, ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED},
    ],
}

# Panel zwave_history event names ("<type>:<event>") that set or clear a notification
# state. Only names observed from a panel are listed; others are ignored when the
# initial state is restored from history.
ZWAVE_NOTIFICATION_PANEL_TYPE: dict[str, ZwaveNotificationType] = {
    "Home Security": ZwaveNotificationType.HOME_SECURITY,
}
ZWAVE_NOTIFICATION_PANEL_IDLE = "State idle"
ZWAVE_NOTIFICATION_PANEL_EVENT: dict[tuple[int, str], int] = {
    (ZwaveNotificationType.HOME_SECURITY, "Intrusion"): ZwaveHomeSecurityEvent.INTRUSION,
}


class ZwaveDeviceClass(Enum):
    Unknown = 0x00
    GenericController = 0x01
    StaticController = 0x02
    AVControlPoint = 0x03
    Display = 0x04
    DoorLock = 0x05
    Thermostat = 0x06
    SensorBinary = 0x07
    SensorMultilevel = 0x08
    Meter = 0x09
    EntryControl = 0x0A
    SemiInteroperable = 0x0B
    Button = 0x0C
    RepeaterSlave = 0x0F
    SwitchBinary = 0x10
    SwitchMultilevel = 0x11
    RemoteSwitchBinary = 0x12
    RemoteSwitchMultilevel = 0x13
    SwitchToggleBinary = 0x14
    SwitchToggleMultilevel = 0x15
    ZIPNode = 0x16
    Ventilation = 0x17
    WindowCovering = 0x18
    BarrierOperator = 0x20
    SensorNotification = 0x21
    SoundSwitch = 0x22
    MeterPulse = 0x23
    ColorSwitch = 0x24
    ClimateControlSchedule = 0x25
    RemoteAssociationActivator = 0x26
    SceneController = 0x27
    SceneSceneActuatorConfiguration = 0x28
    SimpleAVControlPoint = 0x30


DEVICE_CLASSES: dict[int, dict[str, Any]] = {
    0x01: {
        "name": "Remote Controller",
        "specific": {
            0x01: "Portable Remote Controller",
            0x02: "Portable Scene Controller",
            0x03: "Portable Installer Tool",
            0x04: "AV Remote Control",
            0x06: "Simple Remote Control",
        },
    },
    0x02: {
        "name": "Static Controller",
        "specific": {
            0x01: "PC Controller",
            0x02: "Scene Controller",
            0x03: "Static Installer Tool",
            0x04: "Set Top Box",
            0x05: "Sub System Controller",
            0x06: "TV",
            0x07: "Gateway",
        },
    },
    0x03: {
        "name": "AV Control Point",
        "specific": {
            0x01: "Sound Switch",
            0x04: "Satellite Receiver",
            0x11: "Satellite Receiver V2",
            0x12: "Doorbell",
        },
    },
    0x04: {
        "name": "Display",
        "specific": {
            0x01: "Simple Display",
        },
    },
    0x05: {
        "name": "Network Extender",
        "specific": {
            0x01: "Secure Extender",
        },
    },
    0x06: {
        "name": "Appliance",
        "specific": {
            0x01: "General Appliance",
            0x02: "Kitchen Appliance",
            0x03: "Laundry Appliance",
        },
    },
    0x07: {
        "name": "Notification Sensor",
        "specific": {
            0x01: "Notification Sensor",
        },
    },
    0x08: {
        "name": "Thermostat",
        "specific": {
            0x01: "Heating Thermostat",
            0x02: "General Thermostat",
            0x03: "Setback Schedule Thermostat",
            0x04: "Setpoint Thermostat",
            0x05: "Setback Thermostat",
            0x06: "General Thermostat V2",
        },
    },
    0x09: {
        "name": "Window Covering",
        "specific": {
            0x01: "Simple Window Covering Control",
        },
    },
    0x0F: {
        "name": "Repeater Slave",
        "specific": {
            0x01: "Repeater Slave",
            0x02: "Virtual Node",  # OpenZWave only
            0x03: "IR Repeater",  # zwave-js only
        },
    },
    0x10: {
        "name": "Binary Switch",
        "specific": {
            0x01: "Binary Power Switch",
            0x02: "Binary Tunable Color Light",
            0x03: "Binary Scene Switch",
            0x04: "Power Strip",
            0x05: "Siren",
            0x06: "Valve Open/Close",
            0x07: "Irrigation Control",
        },
    },
    0x11: {
        "name": "Multilevel Switch",
        "specific": {
            0x01: "Multilevel Power Switch",
            0x02: "Multilevel Tunable Color Light",
            0x03: "Multiposition Motor",
            0x04: "Multilevel Scene Switch",
            0x05: "Motor Control Class A",
            0x06: "Motor Control Class B",
            0x07: "Motor Control Class C",
            0x08: "Fan Switch",
        },
    },
    0x12: {
        "name": "Remote Switch",
        "specific": {
            0x01: "Binary Remote Switch",
            0x02: "Multilevel Remote Switch",
            0x03: "Binary Toggle Remote Switch",
            0x04: "Multilevel Toggle Remote Switch",
        },
    },
    0x13: {
        "name": "Toggle Switch",
        "specific": {
            0x01: "Binary Toggle Switch",
            0x02: "Multilevel Toggle Switch",
        },
    },
    0x14: {  # OpenZWave only
        "name": "Z/IP Gateway",
        "specific": {
            0x01: "Z/IP Tunneling Gateway",
            0x02: "Z/IP Advanced Gateway",
        },
    },
    0x15: {
        "name": "Z/IP Node",
        "specific": {
            0x01: "Z/IP Tunneling Node",
            0x02: "Z/IP Advanced Node",
        },
    },
    0x16: {
        "name": "Ventilation",
        "specific": {
            0x01: "Residential Heat Recovery Ventilation",
        },
    },
    0x17: {
        "name": "Security Panel",
        "specific": {
            0x01: "Zoned Security Panel",
        },
    },
    0x18: {
        "name": "Wall Controller",
        "specific": {
            0x01: "Basic Wall Controller",
        },
    },
    0x20: {
        "name": "Binary Sensor",
        "specific": {
            0x01: "Routing Binary Sensor",
        },
    },
    0x21: {
        "name": "Multilevel Sensor",
        "specific": {
            0x01: "Routing Multilevel Sensor",
            0x02: "Chimney Fan",  # OpenZWave only
        },
    },
    0x30: {
        "name": "Pulse Meter",
        "specific": {},
    },
    0x31: {
        "name": "Meter",
        "specific": {
            0x01: "Simple Meter",
            0x02: "Advanced Energy Control",
            0x03: "Whole Home Meter Simple",
        },
    },
    0x40: {
        "name": "Entry Control",
        "specific": {
            0x01: "Door Lock",
            0x02: "Advanced Door Lock",
            0x03: "Secure Keypad Door Lock",
            0x04: "Secure Keypad Door Lock Deadbolt",  # OpenZWave only
            0x05: "Secure Door",
            0x06: "Secure Gate",
            0x07: "Secure Barrier Add-on",
            0x08: "Secure Barrier Open Only",
            0x09: "Secure Barrier Close Only",
            0x0A: "Secure Lockbox",
            0x0B: "Secure Keypad",
        },
    },
    0x50: {
        "name": "Semi-Interoperable",
        "specific": {
            0x01: "Energy Production",
        },
    },
    0xA1: {
        "name": "Alarm Sensor",
        "specific": {
            0x01: "Basic Routing Alarm Sensor",
            0x02: "Routing Alarm Sensor",
            0x03: "Basic Zensor Net Alarm Sensor",
            0x04: "Zensor Net Alarm Sensor",
            0x05: "Advanced Zensor Net Alarm Sensor",
            0x06: "Basic Routing Smoke Sensor",
            0x07: "Routing Smoke Sensor",
            0x08: "Basic Zensor Net Smoke Sensor",
            0x09: "Zensor Net Smoke Sensor",
            0x0A: "Advanced Zensor Net Smoke Sensor",
            0x0B: "Alarm Sensor",  # OpenZWave only
        },
    },
    0xFF: {
        "name": "Non-Interoperable",
        "specific": {},
    },
}
