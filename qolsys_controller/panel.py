from __future__ import annotations

import base64
import json
import logging
from collections.abc import Callable
from datetime import datetime, timezone
from functools import partial
from typing import TYPE_CHECKING, Any

from qolsys_controller.automation.device import QolsysAutomationDevice
from qolsys_controller.automation_adc.device import QolsysAutomationDeviceADC
from qolsys_controller.automation_powerg.device import QolsysAutomationDevicePowerG
from qolsys_controller.automation_zigbee.device import QolsysAutomationDeviceZigbee
from qolsys_controller.automation_zwave.device import QolsysAutomationDeviceZwave
from qolsys_controller.camera_ip import QolsysIpCamera
from qolsys_controller.errors import QolsysConfigError
from qolsys_controller.observable import Event

from .database.db import QolsysDB
from .enum_qolsys import (
    AutomationDeviceProtocol,
    PartitionAlarmState,
    PartitionAlarmType,
    PartitionQuickExitState,
    PartitionSystemStatus,
    QolsysNotification,
    QolsysPanelType,
)
from .partition import QolsysPartition
from .scene import QolsysScene
from .users import QolsysUser
from .weather import QolsysForecast, QolsysWeather
from .zone import QolsysZone

LOGGER = logging.getLogger(__name__)

if TYPE_CHECKING:
    from qolsys_controller.controller import QolsysController


class QolsysPanel:
    def __init__(self, controller: QolsysController) -> None:
        self._controller = controller
        self._db = QolsysDB()

        # Panel settings
        self.settings_panel = [
            "PANEL_TAMPER_STATE",
            "AC_STATUS",
            "BATTERY_STATUS",
            "FAIL_TO_COMMUNICATE",
            "SECURE_ARMING",
            "AUTO_BYPASS",
            "AUTO_STAY",
            "AUTO_ARM_STAY",
            "AUTO_EXIT_EXTENSION",
            "FINAL_EXIT_DOOR_ARMING",
            "NO_ARM_LOW_BATTERY",
            "TEMPFORMAT",
            "LANGUAGE",
            "COUNTRY",
            "SYSTEM_TIME",
            "HARDWARE_VERSION",
            "TIMER_NORMAL_ENTRY_DELAY",
            "TIMER_NORMAL_EXIT_DELAY",
            "TIMER_LONG_ENTRY_DELAY",
            "TIMER_LONG_EXIT_DELAY",
            "ZWAVE_CONTROLLER",
            "ZWAVE_CARD",
            "POLICE_PANIC_ENABLED",
            "FIRE_PANIC_ENABLED",
            "AUXILIARY_PANIC_ENABLED",
            "NIGHTMODE_SETTINGS",
            "NIGHT_SETTINGS_STATE",
            "SAFETY_SENSOR_QUICK_EXIT",
            "PARTITIONS",
            "SIX_DIGIT_USER_CODE",
            "SHOW_SECURITY_SENSORS",
            "SYSTEM_LOGGED_IN_USER",
            "PANEL_SCENES_SETTING",
            "CONTROL_4",
            "ZWAVE_FIRM_WARE_VERSION",
            "FINAL_EXIT_DOOR_ARMING",
            "NO_ARM_LOW_BATTERY",
            "MAC_ADDRESS",
            "LAST_UPDATE_IQ_REMOTE_PATCH_CKECKSUM_N",
            "VOLUME_DOORBELL",
            "PANEL_VOLUME",
            "IP_CAMERA_LIST",
        ]

        # What to do after a live database change, for every known table uri: reaction(operation, values)
        self._reactions: dict[str, Callable[[str, dict[str, Any]], None]] = {
            self.db.table_alarmedsensor.uri: self._on_alarmed_sensor,
            self.db.table_automation.uri: self._on_automation,
            self.db.table_country_locale.uri: self._on_no_action,
            self.db.table_dashboard_msgs.uri: self._on_no_action,
            self.db.table_dimmer.uri: self._on_automation_table,
            self.db.table_doorlock.uri: self._on_automation_table,
            self.db.table_eu_event.uri: self._on_no_action,
            self.db.table_heat_map.uri: self._on_no_action,
            self.db.table_history.uri: self._on_no_action,
            self.db.table_iqremotesettings.uri: self._on_no_action,
            self.db.table_iqrouter_network_config.uri: self._on_no_action,
            self.db.table_iqrouter_user_device.uri: self._on_no_action,
            self.db.table_master_slave.uri: self._on_no_action,
            self.db.table_partition.uri: self._on_partition,
            self.db.table_powerg_device.uri: self._on_powerg_device,
            self.db.table_sensor.uri: self._on_sensor,
            self.db.table_sensor_group.uri: self._on_no_action,
            self.db.table_smartsocket.uri: self._on_no_action,
            self.db.table_qolsyssettings.uri: self._on_setting,
            self.db.table_scene.uri: self._on_scene,
            self.db.table_state.uri: self._on_state,
            self.db.table_tcc.uri: self._on_no_action,
            self.db.table_thermostat.uri: self._on_automation_table,
            self.db.table_trouble_conditions.uri: self._on_no_action,
            self.db.table_user.uri: self._on_no_action,
            self.db.table_virtual_device.uri: self._on_virtual_device,
            self.db.table_weather.uri: self._on_weather,
            self.db.table_zigbee_device.uri: self._on_no_action,
            self.db.table_zwave_association_goup.uri: self._on_no_action,
            self.db.table_zwave_history.uri: self._on_zwave_history,
            self.db.table_zwave_node.uri: self._on_zwave_node,
            self.db.table_zwave_other.uri: self._on_automation_table,
            self.db.table_pgm_outputs.uri: self._on_no_action,
            self.db.table_output_rules.uri: self._on_no_action,
            self.db.table_shades.uri: self._on_no_action,
            self.db.table_nest_device.uri: self._on_no_action,
            self.db.table_yale_auth_ids.uri: self._on_no_action,
            self.db.table_ime_data.uri: self._on_no_action,
            self.db.table_camera_request.uri: self._on_no_action,
        }

        self._users: list[QolsysUser] = []
        self._unique_id: str = ""

        self._imei: str = ""
        self._product_type: QolsysPanelType = QolsysPanelType.UNKNOWN

    def read_users_file(self) -> None:
        # Clear existing users list
        self._users.clear()

        # Loading user_code data from users.conf file if exists
        if self._controller.settings.users_file_path.is_file():
            permission = self._controller.pki.secure_file(self._controller.settings.users_file_path)
            LOGGER.debug("Loading data from users.conf file (%s)", permission)
            try:
                path = self._controller.settings.users_file_path
                with path.open("r", encoding="utf-8") as file:
                    try:
                        users = json.load(file)
                        for user in users:
                            LOGGER.debug("Loading user_id %s", user.get("id"))
                            qolsys_user = QolsysUser()
                            qolsys_user.id = user.get("id")
                            qolsys_user.user_code = user.get("user_code")
                            self._users.append(qolsys_user)

                    except json.JSONDecodeError:
                        raise QolsysConfigError("users.conf file json error")

            except FileNotFoundError:
                raise QolsysConfigError("users.conf file not found")

        return

    @property
    def db(self) -> QolsysDB:
        return self._db

    @property
    def PANEL_VOLUME(self) -> str:
        self._PANEL_VOLUME = self.db.get_setting_panel("PANEL_VOLUME")
        return self._PANEL_VOLUME

    @property
    def VOLUME_DOORBELL(self) -> str:
        self._VOLUME_DOORBELL = self.db.get_setting_panel("VOLUME_DOORBELL")
        return self._VOLUME_DOORBELL

    @property
    def PANEL_TAMPER_STATE(self) -> str:
        self._PANEL_TAMPER_STATE = self.db.get_setting_panel("PANEL_TAMPER_STATE")
        return self._PANEL_TAMPER_STATE

    @property
    def AC_STATUS(self) -> str:
        self._AC_STATUS = self.db.get_setting_panel("AC_STATUS")
        return self._AC_STATUS

    @property
    def BATTERY_STATUS(self) -> str:
        self._BATTERY_STATUS = self.db.get_setting_panel("BATTERY_STATUS")
        return self._BATTERY_STATUS

    @property
    def FAIL_TO_COMMUNICATE(self) -> str:
        self._FAIL_TO_COMMUNICATE = self.db.get_setting_panel("FAIL_TO_COMMUNICATE")
        return self._FAIL_TO_COMMUNICATE

    @property
    def SECURE_ARMING(self) -> str:
        self._SECURE_ARMING = self.db.get_setting_panel("SECURE_ARMING")
        return self._SECURE_ARMING

    @property
    def AUTO_BYPASS(self) -> str:
        self._AUTO_BYPASS = self.db.get_setting_panel("AUTO_BYPASS")
        return self._AUTO_BYPASS

    @property
    def AUTO_STAY(self) -> str:
        self._AUTO_STAY = self.db.get_setting_panel("AUTO_STAY")
        return self._AUTO_STAY

    @property
    def AUTO_ARM_STAY(self) -> str:
        self._AUTO_ARM_STAY = self.db.get_setting_panel("AUTO_ARM_STAY")
        return self._AUTO_ARM_STAY

    @property
    def AUTO_EXIT_EXTENSION(self) -> str:
        self._AUTO_EXIT_EXTENSION = self.db.get_setting_panel("AUTO_EXIT_EXTENSION")
        return self._AUTO_EXIT_EXTENSION

    @property
    def FINAL_EXIT_DOOR_ARMING(self) -> str:
        self._FINAL_EXIT_DOOR_ARMING = self.db.get_setting_panel("FINAL_EXIT_DOOR_ARMING")
        return self._FINAL_EXIT_DOOR_ARMING

    @property
    def NO_ARM_LOW_BATTERY(self) -> str:
        self._NO_ARM_LOW_BATTERY = self.db.get_setting_panel("NO_ARM_LOW_BATTERY")
        return self._NO_ARM_LOW_BATTERY

    @property
    def TEMPFORMAT(self) -> str:
        self._TEMPFORMAT = self.db.get_setting_panel("TEMPFORMAT")
        return self._TEMPFORMAT

    @property
    def LANGUAGE(self) -> str:
        self._LANGUAGE = self.db.get_setting_panel("LANGUAGE")
        return self._LANGUAGE

    @property
    def COUNTRY(self) -> str:
        self._COUNTRY = self.db.get_setting_panel("COUNTRY")
        return self._COUNTRY

    @property
    def SYSTEM_TIME(self) -> str:
        self._SYSTEM_TIME = self.db.get_setting_panel("SYSTEM_TIME")
        return self._SYSTEM_TIME

    @property
    def HARDWARE_VERSION(self) -> str:
        self._HARDWARE_VERSION = self.db.get_setting_panel("HARDWARE_VERSION")
        return self._HARDWARE_VERSION

    @property
    def ZWAVE_FIRM_WARE_VERSION(self) -> str:
        self._ZWAVE_FIRM_WARE_VERSION = self.db.get_setting_panel("ZWAVE_FIRM_WARE_VERSION")
        return self._ZWAVE_FIRM_WARE_VERSION

    @property
    def ZWAVE_CONTROLLER(self) -> str:
        self._ZWAVE_CONTROLLER = self.db.get_setting_panel("ZWAVE_CONTROLLER")
        return self._ZWAVE_CONTROLLER

    @property
    def ZWAVE_CARD(self) -> str:
        self._ZWAVE_CARD = self.db.get_setting_panel("ZWAVE_CARD")
        return self._ZWAVE_CARD

    @property
    def POLICE_PANIC_ENABLED(self) -> str:
        self._POLICE_PANIC_ENABLED = self.db.get_setting_panel("POLICE_PANIC_ENABLED")
        return self._POLICE_PANIC_ENABLED

    @property
    def FIRE_PANIC_ENABLED(self) -> str:
        self._FIRE_PANIC_ENABLED = self.db.get_setting_panel("FIRE_PANIC_ENABLED")
        return self._FIRE_PANIC_ENABLED

    @property
    def AUXILIARY_PANIC_ENABLED(self) -> str:
        self._AUXILIARY_PANIC_ENABLED = self.db.get_setting_panel("AUXILIARY_PANIC_ENABLED")
        return self._AUXILIARY_PANIC_ENABLED

    @property
    def PARTITIONS(self) -> str:
        self._PARTITIONS = self.db.get_setting_panel("PARTITIONS")
        return self._PARTITIONS

    @property
    def SIX_DIGIT_USER_CODE(self) -> str:
        self._SIX_DIGIT_USER_CODE = self.db.get_setting_panel("SIX_DIGIT_USER_CODE")
        return self._SIX_DIGIT_USER_CODE

    @property
    def CONTROL_4(self) -> str:
        self._CONTROL_4 = self.db.get_setting_panel("CONTROL_4")
        return self._CONTROL_4

    @property
    def NIGHTMODE_SETTINGS(self) -> str:
        self._NIGHTMODE_SETTINGS = self.db.get_setting_panel("NIGHTMODE_SETTINGS")
        return self._NIGHTMODE_SETTINGS

    @property
    def NIGHT_SETTINGS_STATE(self) -> str:
        self._NIGHT_SETTINGS_STATE = self.db.get_setting_panel("NIGHT_SETTINGS_STATE")
        return self._NIGHT_SETTINGS_STATE

    @property
    def SHOW_SECURITY_SENSORS(self) -> str:
        self._SHOW_SECURITY_SENSORS = self.db.get_setting_panel("SHOW_SECURITY_SENSORS")
        return self._SHOW_SECURITY_SENSORS

    @property
    def TIMER_NORMAL_ENTRY_DELAY(self) -> str:
        self._TIMER_NORMAL_ENTRY_DELAY = self.db.get_setting_panel("TIMER_NORMAL_ENTRY_DELAY")
        return self._TIMER_NORMAL_ENTRY_DELAY

    @property
    def TIMER_NORMAL_EXIT_DELAY(self) -> str:
        self._TIMER_NORMAL_EXIT_DELAY = self.db.get_setting_panel("TIMER_NORMAL_EXIT_DELAY")
        return self._TIMER_NORMAL_EXIT_DELAY

    @property
    def TIMER_LONG_ENTRY_DELAY(self) -> str:
        self._TIMER_LONG_ENTRY_DELAY = self.db.get_setting_panel("TIMER_LONG_ENTRY_DELAY")
        return self._TIMER_LONG_ENTRY_DELAY

    @property
    def MAC_ADDRESS(self) -> str:
        self._MAC_ADDRESS = self.db.get_setting_panel("MAC_ADDRESS")
        return self._MAC_ADDRESS

    @MAC_ADDRESS.setter
    def MAC_ADDRESS(self, value: str) -> None:
        self._MAC_ADDRESS = value

    @property
    def unique_id(self) -> str:
        mac_address = self.MAC_ADDRESS
        return mac_address.replace(":", "")

    @property
    def TIMER_LONG_EXIT_DELAY(self) -> str:
        self._TIMER_LONG_EXIT_DELAY = self.db.get_setting_panel("TIMER_LONG_EXIT_DELAY")
        return self._TIMER_LONG_EXIT_DELAY

    @property
    def LAST_UPDATE_IQ_REMOTE_PATCH_CKECKSUM_N(self) -> str:
        self._LAST_UPDATE_IQ_REMOTE_PATCH_CKECKSUM_N = self.db.get_setting_panel("LAST_UPDATE_IQ_REMOTE_PATCH_CKECKSUM_N")
        return self._LAST_UPDATE_IQ_REMOTE_PATCH_CKECKSUM_N

    @property
    def SAFETY_SENSOR_QUICK_EXIT(self) -> str:
        self._SAFETY_SENSOR_QUICK_EXIT = self.db.get_setting_panel("SAFETY_SENSOR_QUICK_EXIT")
        return self._SAFETY_SENSOR_QUICK_EXIT

    @property
    def imei(self) -> str:
        return self._imei

    @imei.setter
    def imei(self, value: str) -> None:
        self._imei = value

    @property
    def product_type(self) -> QolsysPanelType:
        return self._product_type

    @product_type.setter
    def product_type(self, value: str) -> None:
        try:
            self._product_type = QolsysPanelType(value)
        except ValueError:
            LOGGER.error("Unknown panel product type: %s, please report", value)
            self._product_type = QolsysPanelType.UNKNOWN

    @property
    def SYSTEM_LOGGED_IN_USER(self) -> str:
        self._SYSTEM_LOGGED_IN_USER = self.db.get_setting_panel("SYSTEM_LOGGED_IN_USER")
        return self._SYSTEM_LOGGED_IN_USER

    @SYSTEM_LOGGED_IN_USER.setter
    def SYSTEM_LOGGED_IN_USER(self, value: str) -> None:
        self._SYSTEM_LOGGED_IN_USER = value

    @property
    def PANEL_SCENES_SETTING(self) -> str:
        self._PANEL_SCENES_SETTING = self.db.get_setting_panel("PANEL_SCENES_SETTING")
        return self._PANEL_SCENES_SETTING

    @property
    def IP_CAMERA_LIST(self) -> str:
        return self.db.get_setting_panel("IP_CAMERA_LIST")

    async def load_database(self, database: Any | None) -> None:
        self.db.load_db(database)
        self._controller.state.sync_partitions_data(self.get_partitions_from_db())
        self._controller.state.sync_zones_data(self.get_zones_from_db())
        self._controller.state.sync_automation_devices_data(self.get_automation_devices_from_db())
        self._controller.state.sync_scenes_data(self.get_scenes_from_db())
        self._controller.state.sync_weather_data(self.get_weather_from_db())
        self._controller.state.sync_ip_cameras_data(self.get_ip_camera_list_from_settings())

        LOGGER.debug("sync_data - update automation devices z-wave devices states")
        for autdev in self._controller.state.automation_devices:
            if isinstance(autdev, QolsysAutomationDeviceZwave):
                await autdev.zwave_report()

        # Validate all local user match a Qolsys Panel user
        qolsys_users = self.db.get_users()
        qolsys_user_list = []
        for qolsys_user in qolsys_users:
            try:
                userid = int(qolsys_user.get("userid", ""))
            except ValueError:
                LOGGER.error("Invalid userid in panel database: %s", qolsys_user.get("userid", ""))
                userid = -1

            qolsys_user_list.append(userid)

        for local_user in self._users:
            if local_user.id not in qolsys_user_list:
                LOGGER.error("ID %s from users.conf file not found in panel database", local_user.id)

        # Check associated zone_id in iqremotesettins table
        LOGGER.debug("Checking iqremotesettings table for zone_id matching panel MAC address")
        iqremote_settings_list = self.db.get_iqremote_settings()
        for iqremote in iqremote_settings_list:
            if (
                self._controller.settings.random_mac.replace(":", "").lower()
                == iqremote.get("mac_address", "").replace(":", "").lower()
            ):
                self._controller._zone_id = iqremote.get("zone_id", "")
                LOGGER.debug("Found matching zone_id: %s", self._controller._zone_id)
                break

    # Parse Z-Wave message
    def parse_zwave_message(self, data: dict[str, Any]) -> None:
        zwave = data.get("ZWAVE_RESPONSE", "")
        payload = base64.b64decode(zwave.get("ZWAVE_PAYLOAD", "")).hex()
        node_id: str = str(zwave.get("NODE_ID", 0))

        # Update Atomation Device Z-Wave Service with raw payload
        automation_device = self._controller.state.automation_device(node_id)
        if isinstance(automation_device, QolsysAutomationDeviceZwave):
            automation_device.update_raw(bytes.fromhex(payload))

    # Parse panel update to database
    def parse_iq2meid_message(self, data: dict[str, Any]) -> None:
        eventName = data.get("eventName")

        match eventName:
            case "stopScreenCapture":
                pass

            case "primaryDisconnect":
                LOGGER.info("Main Panel Disconnect")
                self._controller.panel_disconnected.set()

            case "chime":
                LOGGER.debug("Chime Event: %s", json.dumps(data))
                self._controller.state.notify(Event(QolsysNotification.PANEL_CHIME, self, data))

            case "eventNameDoorBell":
                LOGGER.debug("Doorbell Event: %s", json.dumps(data))
                self._controller.state.notify(Event(QolsysNotification.PANEL_DOORBELL, self, data))

                # Add individual IP Camera Notification
                camera = self._controller.state.ip_camera(data.get("cameraId", ""))
                if camera:
                    camera.update_event(data)

            case "dbChanged":
                self._parse_db_changed(data)

            case _:
                LOGGER.debug("iq2meid - Unknow event: %s", eventName)
                LOGGER.debug(data)

    def _parse_db_changed(self, data: dict[str, Any]) -> None:
        op = data.get("dbOperation", "")
        uri = data.get("uri", "")
        values = data.get("contentValues") or {}

        table = self.db.get_table(uri)
        if table is None:
            LOGGER.debug("iq2meid unknown uri: %s", uri)
            LOGGER.debug(data)
            return

        reaction = self._reactions.get(uri)
        if table is self.db.table_qolsyssettings:
            # Read the current setting before it is overwritten, to notify only on a real change
            reaction = partial(self._on_setting, old=self.db.get_setting_panel(values.get("name", "")))

        if table.apply(op, data) and reaction:
            reaction(op, values)

    def _on_no_action(self, op: str, values: dict[str, Any]) -> None:
        # Only the database needs to be updated
        match op:
            case "insert":
                pass
            case "update":
                pass
            case "delete":
                pass

    def _on_setting(self, op: str, values: dict[str, Any], old: str = "") -> None:
        name = values.get("name", "")
        new_value = values.get("value", "")

        match op:
            case "insert":
                self._update_partition_setting(values)
            case "update":
                # Update Panel Settings - Send notification if setting has changed
                if name in self.settings_panel and old != new_value:
                    LOGGER.debug("Panel Setting - %s: %s", name, new_value)
                    self._controller.state.notify(Event(QolsysNotification.PANEL_SETTINGS_UPDATE, self, self.to_event_dict()))

                self._update_partition_setting(values)
            case "delete":
                pass

    def _update_partition_setting(self, values: dict[str, Any]) -> None:
        new_value = values.get("value", "")
        partition = self._controller.state.partition(values.get("partition_id", ""))
        if partition is None:
            return

        match values.get("name", ""):
            case "SYSTEM_STATUS":
                try:
                    partition.system_status = PartitionSystemStatus(new_value)
                except ValueError:
                    LOGGER.error("Partition%s (%s) - unknown SYSTEM_STATUS: %s", partition.id, partition.name, new_value)
                    partition.system_status = PartitionSystemStatus.UNKNOWN
            case "SYSTEM_STATUS_CHANGED_TIME":
                partition.system_status_changed_time = new_value
            case "EXIT_SOUNDS":
                partition.exit_sounds = new_value
            case "ENTRY_DELAYS":
                partition.entry_delays = new_value

    def _on_state(self, op: str, values: dict[str, Any]) -> None:
        new_value = values.get("value", "")
        partition = self._controller.state.partition(values.get("partition_id", ""))
        if partition is None:
            return

        match op:
            case "insert" | "update":
                match values.get("name", ""):
                    case "ALARM_STATE":
                        try:
                            partition.alarm_state = PartitionAlarmState(new_value)
                        except ValueError:
                            LOGGER.error("Partition%s (%s) - unknown ALARM_STATE: %s", partition.id, partition.name, new_value)
                            partition.alarm_state = PartitionAlarmState.UNKNOWN
                    case "QUICK_EXIT_STATE":
                        delay = 0
                        start_time = 0
                        extra = values.get("extraparams", "")
                        if extra:
                            try:
                                extra_json = json.loads(extra)
                                delay = int(extra_json.get("delayPageTime", 0) or 0)
                                start_time = int(extra_json.get("stateChangeTime", 0) or 0)
                            except (ValueError, TypeError, json.JSONDecodeError):
                                pass
                        try:
                            partition.quick_exit_state = PartitionQuickExitState(new_value)
                            partition.quick_exit_delay = delay
                            partition.quick_exit_start_time = start_time
                        except ValueError:
                            LOGGER.error(
                                "Partition%s (%s) - Invalid quick_exit_state: %s", partition.id, partition.name, new_value
                            )
            case "delete":
                pass

    def _on_partition(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert" | "delete":
                self._controller.state.sync_partitions_data(self.get_partitions_from_db())
            case "update":
                partition = self._controller.state.partition(values.get("partition_id", ""))
                if partition is not None:
                    partition.update_partition(values)

    def _on_alarmed_sensor(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert":
                partition = self._controller.state.partition(values.get("partition_id", ""))
                if partition is not None:
                    # Add new alarm type to partition
                    try:
                        partition.append_alarm_type([PartitionAlarmType(values.get("sgroup", ""))])
                    except ValueError:
                        LOGGER.error("PLEASE REPORT: Unknown alarm type: %s", values.get("sgroup", ""))
                        partition.append_alarm_type([PartitionAlarmType.EMPTY])
            case "update":
                pass
            case "delete":
                self._controller.state.sync_partitions_data(self.get_partitions_from_db())

    def _on_sensor(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert" | "delete":
                self._controller.state.sync_zones_data(self.get_zones_from_db())
            case "update":
                zone = self._controller.state.zone(zone_id=values.get("zoneid", ""))
                if zone is not None:
                    zone.update(values)

    def _on_powerg_device(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert" | "update":
                zone = self._controller.state.zone_from_short_id(values.get("shortID", ""))
                if zone is not None:
                    zone.update_powerg(values)
            case "delete":
                pass

    def _on_automation(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "update":
                automation_device = self._controller.state.automation_device(values.get("virtual_node_id", ""))
                if automation_device is not None:
                    automation_device.update_automation_device(values)
            case "insert" | "delete":
                self._controller.state.sync_automation_devices_data(self.get_automation_devices_from_db())

    def _on_zwave_node(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert" | "delete":
                self._controller.state.sync_automation_devices_data(self.get_automation_devices_from_db())
            case "update":
                automation_device = self._controller.state.automation_device(values.get("node_id", ""))
                if isinstance(automation_device, QolsysAutomationDeviceZwave):
                    automation_device.update_zwave_device(values)

    def _on_zwave_history(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert":
                # Only live rows reach here; the startup database load must not replay old events
                automation_device = self._controller.state.automation_device(values.get("node_id", ""))
                if automation_device is not None:
                    automation_device.notify(Event(QolsysNotification.AUTOMATION_HISTORY_EVENT, automation_device, values))
            case "update":
                pass
            case "delete":
                pass

    def _on_virtual_device(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert" | "delete":
                self._controller.state.sync_automation_devices_data(self.get_automation_devices_from_db())
            case "update":
                # Update ADC devices in automation devices list
                automation_device = self._controller.state.automation_device(values.get("device_id", ""))
                if isinstance(automation_device, QolsysAutomationDeviceADC):
                    automation_device.update_adc_device(values)

    def _on_automation_table(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert" | "delete":
                self._controller.state.sync_automation_devices_data(self.get_automation_devices_from_db())
            case "update":
                pass

    def _on_scene(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert" | "delete" | "update":
                scene = self._controller.state.scene(values.get("scene_id", ""))
                if scene is not None:
                    scene.update(values)

    def _on_weather(self, op: str, values: dict[str, Any]) -> None:
        match op:
            case "insert" | "update" | "delete":
                self._controller.state.sync_weather_data(self.get_weather_from_db())

    def check_user(self, user_code: str) -> int:
        for user in self._users:
            if user.user_code == user_code:
                return user.id

        # No valid user code found
        return -1

    def get_automation_devices_from_db(self) -> list[QolsysAutomationDevice]:
        allowed_protocols = [
            AutomationDeviceProtocol.POWERG,
            AutomationDeviceProtocol.ZIGBEE,
            AutomationDeviceProtocol.ZWAVE,
            AutomationDeviceProtocol.ADC,
        ]

        automation_devices: list[QolsysAutomationDevice] = []
        devices_list = self.db.get_automation_devices()

        # Add all device in automation content provider table
        for device in devices_list:
            try:
                protocol = AutomationDeviceProtocol(device.get("protocol", ""))
            except ValueError:
                protocol = AutomationDeviceProtocol.UNKNOWN

            new_device: QolsysAutomationDevice | None = None

            match protocol:
                case AutomationDeviceProtocol.POWERG:
                    new_device = QolsysAutomationDevicePowerG(self._controller, device)

                case AutomationDeviceProtocol.ZWAVE:
                    node_id = device.get("virtual_node_id", "")
                    zwave_node = self.db.get_zwave_device(node_id)
                    if zwave_node is not None:
                        new_device = QolsysAutomationDeviceZwave(self._controller, zwave_node, device)

                case AutomationDeviceProtocol.ZIGBEE:
                    new_device = QolsysAutomationDeviceZigbee(self._controller, device)

                case _:
                    LOGGER.debug("Unknown protocol for automation device: %s", protocol)
                    LOGGER.debug(device)

            if new_device is not None and protocol in allowed_protocols:
                automation_devices.append(new_device)

        # Add other Z-Wave devices that are not in automation content provider
        if AutomationDeviceProtocol.ZWAVE in allowed_protocols:
            for zwave_device in self.db.get_zwave_devices():
                node_type = zwave_device.get("node_type", "")

                if node_type in [
                    "Energy Clamp",
                    "Thermometer",
                    "External Siren",
                    "Garage Door",
                    "Repeater",
                    "Smart Socket",
                    "Water Valve",
                ]:
                    zwave_id = zwave_device.get("node_id", "")
                    if not zwave_id:
                        LOGGER.debug("Skipping Z-Wave device with empty node_id")
                        continue

                    if any(d.virtual_node_id == zwave_id for d in automation_devices):
                        LOGGER.debug(
                            "AutDev%s: Z-Wave device with the same virtual_node_id already exists, skipping", zwave_id
                        )
                        continue

                    new_zwave_device = QolsysAutomationDeviceZwave(self._controller, zwave_device, {})
                    new_zwave_device.virtual_node_id = zwave_id
                    new_zwave_device.device_type = node_type
                    automation_devices.append(new_zwave_device)

        # Add virtual adc devices
        if AutomationDeviceProtocol.ADC in allowed_protocols:
            adc_devices = self.db.get_adc_devices()
            for adc_device in adc_devices:
                adc_id = adc_device.get("device_id", "")
                if not adc_id:
                    LOGGER.debug("Skipping ADC device with empty device_id")
                    continue

                if any(d.virtual_node_id == adc_id for d in automation_devices):
                    LOGGER.debug("AutDev%s: ADC device with the same virtual_node_id already exists, skipping", adc_id)
                    continue

                new_adc_device = QolsysAutomationDeviceADC(self._controller, adc_device)
                automation_devices.append(new_adc_device)

        return automation_devices

    def get_scenes_from_db(self) -> list[QolsysScene]:
        scenes = []
        scenes_list: list[dict[str, str]] = self.db.get_scenes()

        # Create scenes array
        for scene_info in scenes_list:
            scenes.append(QolsysScene(scene_info))

        return scenes

    def get_ip_camera_list_from_settings(self) -> list[QolsysIpCamera]:
        cameras: list[QolsysIpCamera] = []

        raw = self.IP_CAMERA_LIST
        if not raw:
            return cameras

        try:
            camera_list = json.loads(raw)
        except (ValueError, json.JSONDecodeError):
            LOGGER.warning("Unable to parse IP_CAMERA_LIST setting: %s", raw)
            return cameras

        if not isinstance(camera_list, list):
            return cameras

        # Create IP camera array
        for camera_info in camera_list:
            if not isinstance(camera_info, dict):
                continue

            camera_id = str(camera_info.get("cameraId", ""))
            camera_name = str(camera_info.get("name", ""))
            if not camera_id:
                continue

            cameras.append(QolsysIpCamera(camera_id, camera_name))

        return cameras

    def get_weather_from_db(self) -> QolsysWeather:
        weather = QolsysWeather()
        forecast_dic_list: list[dict[str, str]] = self.db.get_weather()

        forecast_obj_list = []
        for forecast in forecast_dic_list:
            forecast_obj_list.append(QolsysForecast(forecast))

        # Create weather array
        weather.update(forecast_obj_list)

        return weather

    def get_zones_from_db(self) -> list[QolsysZone]:
        zones = []
        zones_list: list[dict[str, str]] = self.db.get_zones()

        # Create sensors array
        for zone_info in zones_list:
            new_zone = QolsysZone(zone_info, self._controller.settings)

            if new_zone.current_capability == "POWERG":
                powerg_dict = self.db.get_powerg(short_id=new_zone.shortID)
                if powerg_dict is not None:
                    new_zone.update_powerg(powerg_dict)

            zones.append(new_zone)

        return zones

    def get_partitions_from_db(self) -> list[QolsysPartition]:
        partitions = []
        partition_list: list[dict[str, str]] = self.db.get_partitions()

        # Create partitions array
        for partition_dict in partition_list:
            partition_id = partition_dict["partition_id"]

            settings_dict = {
                "SYSTEM_STATUS": self.db.get_setting_partition("SYSTEM_STATUS", partition_id) or "UNKNOWN",
                "SYSTEM_STATUS_CHANGED_TIME": self.db.get_setting_partition("SYSTEM_STATUS_CHANGED_TIME", partition_id) or "",
                "EXIT_SOUNDS": self.db.get_setting_partition("EXIT_SOUNDS", partition_id) or "",
                "ENTRY_DELAYS": self.db.get_setting_partition("ENTRY_DELAYS", partition_id) or "",
            }

            alarm_type = []
            for alarm in self.db.get_alarm_type(partition_id):
                try:
                    alarm_type.append(PartitionAlarmType(alarm))
                except ValueError:
                    LOGGER.error("PLEASE REPORT: Unknown alarm type: %s", alarm)
                    alarm_type.append(PartitionAlarmType.EMPTY)

            alarm_state_raw = self.db.get_state_partition("ALARM_STATE", partition_id) or "UNKNOWN"
            try:
                alarm_state = PartitionAlarmState(alarm_state_raw)
            except ValueError:
                LOGGER.error("Partition%s - unknown ALARM_STATE: %s", partition_id, alarm_state_raw)
                alarm_state = PartitionAlarmState.UNKNOWN

            quick_exit_state_raw = self.db.get_state_partition("QUICK_EXIT_STATE", partition_id) or "None"
            try:
                quick_exit_state = PartitionQuickExitState(quick_exit_state_raw)
            except ValueError:
                LOGGER.error("Partition%s - unknown QUICK_EXIT_STATE: %s", partition_id, quick_exit_state_raw)
                quick_exit_state = PartitionQuickExitState.UNKNOWN

            partition = QolsysPartition(
                self._controller, partition_dict, settings_dict, alarm_state, alarm_type, quick_exit_state
            )
            partitions.append(partition)

        return partitions

    def to_event_dict(self) -> dict[str, str]:
        return {
            "product_type": self.product_type.name,
            "hardware_version": self.HARDWARE_VERSION,
            "mac_address": self.MAC_ADDRESS,
            "panel_tamper_state": self.PANEL_TAMPER_STATE,
            "ac_status": self.AC_STATUS,
            "battery_status": self.BATTERY_STATUS,
            "fail_to_communicate": self.FAIL_TO_COMMUNICATE,
            "country": self.COUNTRY,
            "language": self.LANGUAGE,
            "temp_format": self.TEMPFORMAT,
            "zwave_firmware_version": self.ZWAVE_FIRM_WARE_VERSION,
            "zwave_card": self.ZWAVE_CARD,
            "zwave_controller": self.ZWAVE_CONTROLLER,
            "partitions": self.PARTITIONS,
            "control_4": self.CONTROL_4,
            "six_digit_user_code": self.SIX_DIGIT_USER_CODE,
            "secure_arming": self.SECURE_ARMING,
            "auto_stay": self.AUTO_STAY,
            "auto_bypass": self.AUTO_BYPASS,
            "auto_arm_stay": self.AUTO_ARM_STAY,
            "auto_exit_extension": self.AUTO_EXIT_EXTENSION,
            "final_exit_door_arming": self.FINAL_EXIT_DOOR_ARMING,
            "no_arm_low_battery": self.NO_ARM_LOW_BATTERY,
            "timer_normal_entry_delay": self.TIMER_NORMAL_ENTRY_DELAY,
            "timer_normal_exit_delay": self.TIMER_NORMAL_EXIT_DELAY,
            "timer_long_entry_delay": self.TIMER_LONG_ENTRY_DELAY,
            "timer_long_exit_delay": self.TIMER_LONG_EXIT_DELAY,
            "auxiliary_panic_enabled": self.AUXILIARY_PANIC_ENABLED,
            "fire_panic_enabled": self.FIRE_PANIC_ENABLED,
            "police_panic_enabled": self.POLICE_PANIC_ENABLED,
            "nightmode_settings": self.NIGHTMODE_SETTINGS,
            "night_settings_state": self.NIGHT_SETTINGS_STATE,
            "show_security_sensors": self.SHOW_SECURITY_SENSORS,
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }

    def dump(self) -> None:
        LOGGER.debug("*** Qolsys Panel Information ***")
        LOGGER.debug("Product Type: %s", self.product_type.name)
        LOGGER.debug("Hardware Version: %s", self.HARDWARE_VERSION)
        LOGGER.debug("MAC Address: %s", self.MAC_ADDRESS)
        LOGGER.debug("Unique ID: %s", self.unique_id)
        LOGGER.debug("Panel Tamper State: %s", self.PANEL_TAMPER_STATE)
        LOGGER.debug("AC Status: %s", self.AC_STATUS)
        LOGGER.debug("Battery Status: %s", self.BATTERY_STATUS)
        LOGGER.debug("Country: %s", self.COUNTRY)
        LOGGER.debug("Language: %s", self.LANGUAGE)
        LOGGER.debug("Temp Format: %s", self.TEMPFORMAT)
        LOGGER.debug("Z-Wave Firmware Version: %s", self.ZWAVE_FIRM_WARE_VERSION)
        LOGGER.debug("Z-Wave Card Present: %s", self.ZWAVE_CARD)
        LOGGER.debug("Z-Wave Controller Enabled: %s", self.ZWAVE_CONTROLLER)
        LOGGER.debug("Partitions Enabled: %s", self.PARTITIONS)
        LOGGER.debug("Control4 Enabled: %s", self.CONTROL_4)
        LOGGER.debug("Six Digit User Code Enabled: %s", self.SIX_DIGIT_USER_CODE)
        LOGGER.debug("Secure Arming: %s", self.SECURE_ARMING)
        LOGGER.debug("Auto-Stay: %s", self.AUTO_STAY)
        LOGGER.debug("Auto-Bypass: %s", self.AUTO_BYPASS)
        LOGGER.debug("Auto-Arm-Stay: %s", self.AUTO_ARM_STAY)
        LOGGER.debug("Auto-Exit-Extension: %s", self.AUTO_EXIT_EXTENSION)
        LOGGER.debug("Final-Exit-Door-Arming: %s", self.FINAL_EXIT_DOOR_ARMING)
        LOGGER.debug("No-Arm-Low-Battery: %s", self.NO_ARM_LOW_BATTERY)
        LOGGER.debug("Normal Entry Delay: %s", self.TIMER_NORMAL_ENTRY_DELAY)
        LOGGER.debug("Normal Exit Delay: %s", self.TIMER_NORMAL_EXIT_DELAY)
        LOGGER.debug("Long Entry Delay: %s", self.TIMER_LONG_ENTRY_DELAY)
        LOGGER.debug("Long Exit Delay: %s", self.TIMER_LONG_EXIT_DELAY)
        LOGGER.debug("Auxiliary Panic Enabled: %s", self.AUXILIARY_PANIC_ENABLED)
        LOGGER.debug("Fire Panic Enabled: %s", self.FIRE_PANIC_ENABLED)
        LOGGER.debug("Police Panic Enabled: %s", self.POLICE_PANIC_ENABLED)
        LOGGER.debug("Night Mode Settings: %s", self.NIGHTMODE_SETTINGS)
        LOGGER.debug("Night Mode Settings Stage: %s", self.NIGHT_SETTINGS_STATE)
        LOGGER.debug("Show Security Sensors: %s", self.SHOW_SECURITY_SENSORS)
        LOGGER.debug("Safety Sensor Quick Exit: %s", self.SAFETY_SENSOR_QUICK_EXIT)

        LOGGER.debug("*** Plugin Information ***")
        LOGGER.debug("Motion Delay Enabled: %s", self._controller.settings.motion_sensor_delay)
        LOGGER.debug("Motion Delay Value: %s", self._controller.settings.motion_sensor_delay_sec)

        LOGGER.debug("Panel Volume: %s", self.PANEL_VOLUME)
        LOGGER.debug("Doorbell Volume Level: %s", self.VOLUME_DOORBELL)
