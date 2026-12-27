from __future__ import annotations  # noqa: INP001

import logging
import sqlite3
from typing import TYPE_CHECKING, Any

from qolsys_controller.automation.device import QolsysAutomationDevice
from qolsys_controller.automation_adc.device import QolsysAutomationDeviceADC
from qolsys_controller.automation_powerg.device import QolsysAutomationDevicePowerG
from qolsys_controller.automation_zigbee.device import QolsysAutomationDeviceZigbee
from qolsys_controller.automation_zwave.device import QolsysAutomationDeviceZwave
from qolsys_controller.enum_qolsys import (
    AutomationDeviceProtocol,
    PartitionAlarmState,
    PartitionAlarmType,
    PartitionQuickExitState,
)
from qolsys_controller.partition import QolsysPartition
from qolsys_controller.scene import QolsysScene
from qolsys_controller.weather import QolsysForecast, QolsysWeather
from qolsys_controller.zone import QolsysZone

from .table import QolsysTable
from .table_alarmedsensor import QolsysTableAlarmedSensor
from .table_allsensor import QolsysTableAllSensor
from .table_automation import QolsysTableAutomation
from .table_camera_request import QolsysCameraRequest
from .table_country_locale import QolsysTableCountryLocale
from .table_dashboard_msgs import QolsysTableDashboardMsgs
from .table_dimmerlight import QolsysTableDimmerLight
from .table_doorlock import QolsysTableDoorLock
from .table_eu_event import QolsysTableEuEvent
from .table_heat_map import QolsysTableHeatMap
from .table_history import QolsysTableHistory
from .table_ime_data import QolsysTableImeData
from .table_iqremotesettings import QolsysTableIqRemoteSettings
from .table_iqrouter_network_config import QolsysTableIqRouterNetworkConfig
from .table_iqrouter_user_device import QolsysTableIqRouterUserDevice
from .table_master_slave import QolsysTableMasterSlave
from .table_nest_device import QolsysTableNestDevice
from .table_output_rules import QolsysTableOutputRules
from .table_partition import QolsysTablePartition
from .table_pgm_outputs import QolsysTablePgmOutputs
from .table_powerg_device import QolsysTablePowerGDevice
from .table_qolsyssettings import QolsysTableQolsysSettings
from .table_scene import QolsysTableScene
from .table_sensor import QolsysTableSensor
from .table_sensor_group import QolsysTableSensorGroup
from .table_shades import QolsysTableShades
from .table_smartsocket import QolsysTableSmartSocket
from .table_state import QolsysTableState
from .table_tcc import QolsysTableTcc
from .table_thermostat import QolsysTableThermostat
from .table_trouble_conditions import QolsysTableTroubleConditions
from .table_user import QolsysTableUser
from .table_virtual_device import QolsysTableVirtualDevice
from .table_weather import QolsysTableWeather
from .table_yale_auth_ids import QolsysTableYaleAuthIds
from .table_zigbee_device import QolsysTableZigbeeDevice
from .table_zwave_association_group import QolsysTableZwaveAssociationGroup
from .table_zwave_history import QolsysTableZwaveHistory
from .table_zwave_node import QolsysTableZwaveNode
from .table_zwave_other import QolsysTableZwaveOther

LOGGER = logging.getLogger(__name__)

if TYPE_CHECKING:
    from qolsys_controller.controller import QolsysController


class QolsysDB:
    def __init__(self, controller: QolsysController) -> None:  # noqa: PLR0915
        self._controller = controller
        self._db: sqlite3.Connection = sqlite3.connect(":memory:")
        self._cursor: sqlite3.Cursor = self._db.cursor()

        self.table_alarmedsensor = QolsysTableAlarmedSensor(self.db, self.cursor)
        self.table_all_sensor = QolsysTableAllSensor(self.db, self.cursor)
        self.table_automation = QolsysTableAutomation(self.db, self.cursor)
        self.table_country_locale = QolsysTableCountryLocale(self.db, self.cursor)
        self.table_dashboard_msgs = QolsysTableDashboardMsgs(self.db, self.cursor)
        self.table_dimmer = QolsysTableDimmerLight(self.db, self.cursor)
        self.table_doorlock = QolsysTableDoorLock(self.db, self.cursor)
        self.table_eu_event = QolsysTableEuEvent(self.db, self.cursor)
        self.table_heat_map = QolsysTableHeatMap(self.db, self.cursor)
        self.table_history = QolsysTableHistory(self.db, self.cursor)
        self.table_iqremotesettings = QolsysTableIqRemoteSettings(self.db, self.cursor)
        self.table_iqrouter_network_config = QolsysTableIqRouterNetworkConfig(self.db, self.cursor)
        self.table_iqrouter_user_device = QolsysTableIqRouterUserDevice(self.db, self.cursor)
        self.table_master_slave = QolsysTableMasterSlave(self.db, self.cursor)
        self.table_partition = QolsysTablePartition(self.db, self.cursor)
        self.table_powerg_device = QolsysTablePowerGDevice(self.db, self.cursor)
        self.table_sensor = QolsysTableSensor(self.db, self.cursor)
        self.table_sensor_group = QolsysTableSensorGroup(self.db, self.cursor)
        self.table_smartsocket = QolsysTableSmartSocket(self.db, self.cursor)
        self.table_qolsyssettings = QolsysTableQolsysSettings(self.db, self.cursor)
        self.table_scene = QolsysTableScene(self.db, self.cursor)
        self.table_state = QolsysTableState(self.db, self.cursor)
        self.table_tcc = QolsysTableTcc(self.db, self.cursor)
        self.table_thermostat = QolsysTableThermostat(self.db, self.cursor)
        self.table_trouble_conditions = QolsysTableTroubleConditions(self.db, self.cursor)
        self.table_user = QolsysTableUser(self.db, self.cursor)
        self.table_virtual_device = QolsysTableVirtualDevice(self.db, self.cursor)
        self.table_weather = QolsysTableWeather(self.db, self.cursor)
        self.table_zigbee_device = QolsysTableZigbeeDevice(self.db, self.cursor)
        self.table_zwave_association_goup = QolsysTableZwaveAssociationGroup(self.db, self.cursor)
        self.table_zwave_history = QolsysTableZwaveHistory(self.db, self.cursor)
        self.table_zwave_node = QolsysTableZwaveNode(self.db, self.cursor)
        self.table_zwave_other = QolsysTableZwaveOther(self.db, self.cursor)
        self.table_pgm_outputs = QolsysTablePgmOutputs(self.db, self.cursor)
        self.table_output_rules = QolsysTableOutputRules(self.db, self.cursor)
        self.table_shades = QolsysTableShades(self.db, self.cursor)
        self.table_nest_device = QolsysTableNestDevice(self.db, self.cursor)
        self.table_yale_auth_ids = QolsysTableYaleAuthIds(self.db, self.cursor)
        self.table_ime_data = QolsysTableImeData(self.db, self.cursor)
        self.table_camera_request = QolsysCameraRequest(self.db, self.cursor)

        self._table_array: list[QolsysTable] = [table for table in vars(self).values() if isinstance(table, QolsysTable)]

    @property
    def db(self) -> sqlite3.Connection:
        return self._db

    @property
    def cursor(self) -> sqlite3.Cursor:
        return self._cursor

    def _fetch_all(self, query: str, params: tuple[str, ...] = ()) -> list[dict[str, str]]:
        self.cursor.execute(query, params)
        columns = [description[0] for description in self.cursor.description]
        return [dict(zip(columns, row, strict=True)) for row in self.cursor.fetchall()]

    def get_automation_devices(self) -> list[QolsysAutomationDevice]:
        allowed_protocols = [
            AutomationDeviceProtocol.POWERG,
            AutomationDeviceProtocol.ZIGBEE,
            AutomationDeviceProtocol.ZWAVE,
            AutomationDeviceProtocol.ADC,
        ]

        automation_devices: list[QolsysAutomationDevice] = []
        devices_list = self._fetch_all(f"SELECT * FROM {self.table_automation.table} ORDER BY _id")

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
                    zwave_node = self.get_zwave_device(node_id)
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
            for zwave_device in self.get_zwave_devices():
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
            adc_devices = self.get_adc_devices()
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

    def get_users(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_user.table} ORDER BY _id")

    def get_master_slave(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_master_slave.table}")

    def get_iqremote_settings(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_iqremotesettings.table}")

    def get_scenes(self) -> list[QolsysScene]:
        rows = self._fetch_all(f"SELECT * FROM {self.table_scene.table} ORDER BY scene_id")
        return [QolsysScene(row) for row in rows]

    def get_partitions(self) -> list[QolsysPartition]:
        partitions = []
        partition_list = self._fetch_all(f"SELECT * FROM {self.table_partition.table} ORDER BY partition_id")

        # Create partitions array
        for partition_dict in partition_list:
            partition_id = partition_dict["partition_id"]

            settings_dict = {
                "SYSTEM_STATUS": self.get_setting_partition("SYSTEM_STATUS", partition_id) or "UNKNOWN",
                "SYSTEM_STATUS_CHANGED_TIME": self.get_setting_partition("SYSTEM_STATUS_CHANGED_TIME", partition_id) or "",
                "EXIT_SOUNDS": self.get_setting_partition("EXIT_SOUNDS", partition_id) or "",
                "ENTRY_DELAYS": self.get_setting_partition("ENTRY_DELAYS", partition_id) or "",
            }

            alarm_type = []
            for alarm in self.get_alarm_type(partition_id):
                try:
                    alarm_type.append(PartitionAlarmType(alarm))
                except ValueError:
                    LOGGER.error("PLEASE REPORT: Unknown alarm type: %s", alarm)
                    alarm_type.append(PartitionAlarmType.EMPTY)

            alarm_state_raw = self.get_state_partition("ALARM_STATE", partition_id) or "UNKNOWN"
            try:
                alarm_state = PartitionAlarmState(alarm_state_raw)
            except ValueError:
                LOGGER.error("Partition%s - unknown ALARM_STATE: %s", partition_id, alarm_state_raw)
                alarm_state = PartitionAlarmState.UNKNOWN

            quick_exit_state_raw = self.get_state_partition("QUICK_EXIT_STATE", partition_id) or "None"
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

    def get_adc_devices(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_virtual_device.table} ORDER BY CAST(device_id AS INTEGER)")

    def get_zwave_device(self, node_id: str) -> dict[str, str] | None:
        try:
            rows = self._fetch_all(f"SELECT * FROM {self.table_zwave_node.table} WHERE node_id = ?", (node_id,))

            if not rows:
                LOGGER.debug("Zwave node_id %s not found", node_id)
                return None

            return rows[0]

        except sqlite3.Error:
            LOGGER.exception("Error getting Zwave device info for node_id %s", node_id)
            return None

    def get_zwave_history(self, node_id: str) -> list[dict[str, str]]:
        try:
            return self._fetch_all(f"SELECT * FROM {self.table_zwave_history.table} WHERE node_id = ?", (node_id,))

        except sqlite3.Error:
            LOGGER.exception("Error getting Zwave history for node_id %s", node_id)
            return []

    def get_zwave_devices(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_zwave_node.table} ORDER BY CAST(node_id AS INTEGER)")

    def get_zwave_other_devices(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_zwave_other.table} ORDER BY CAST(node_id AS INTEGER)")

    def get_locks(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_doorlock.table} ORDER BY CAST(node_id AS INTEGER)")

    def get_thermostats(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_thermostat.table} ORDER BY CAST(node_id AS INTEGER)")

    def get_dimmers(self) -> list[dict[str, str]]:
        return self._fetch_all(f"SELECT * FROM {self.table_dimmer.table} ORDER BY CAST(node_id AS INTEGER)")

    def get_zones(self) -> list[QolsysZone]:
        rows = self._fetch_all(f"SELECT * FROM {self.table_sensor.table} ORDER BY CAST(zoneid AS INTEGER)")
        zones = [QolsysZone(row, self._controller.settings) for row in rows]

        for zone in zones:
            if zone.current_capability == "POWERG":
                powerg_dict = self.get_powerg(short_id=zone.shortID)
                if powerg_dict is not None:
                    zone.update_powerg(powerg_dict)

        return zones

    def get_weather(self) -> QolsysWeather:
        rows = self._fetch_all(f"SELECT * FROM {self.table_weather.table} ORDER BY _id")
        weather = QolsysWeather()
        weather.update([QolsysForecast(row) for row in rows])
        return weather

    def get_powerg(self, short_id: str) -> dict[str, str] | None:
        try:
            rows = self._fetch_all(f"SELECT * FROM {self.table_powerg_device.table} WHERE shortID = ?", (short_id,))

            if not rows:
                LOGGER.debug("%s value not found", short_id)
                return None

            return rows[0]

        except sqlite3.Error:
            LOGGER.exception("Error getting PowerG device info for shortID %s", short_id)
            return None

    def get_setting_panel(self, setting: str) -> str:
        self.cursor.execute(
            f"""SELECT value FROM {self.table_qolsyssettings.table}
                             WHERE name = ? and partition_id  = ? """,
            (setting, "0"),
        )
        row = self.cursor.fetchone()

        if row is None:
            return ""

        return str(row[0])

    def get_setting_partition(self, setting: str, partition_id: str) -> str:
        self.cursor.execute(
            f"""SELECT value FROM {self.table_qolsyssettings.table}
                             WHERE name = ? and partition_id  = ? """,
            (setting, partition_id),
        )
        row = self.cursor.fetchone()

        if row is None:
            LOGGER.debug("%s value not found", setting)
            return ""

        return str(row[0])

    def get_state_partition(self, state: str, partition_id: str) -> str | None:
        self.cursor.execute(
            f"""SELECT value FROM {self.table_state.table} WHERE name = ? and partition_id  = ? """, (state, partition_id)
        )
        row = self.cursor.fetchone()

        if row is None:
            LOGGER.debug("%s value not found", state)
            return None

        return str(row[0])

    def get_alarm_type(self, partition_id: str) -> list[str]:
        alarm_type = []
        self.cursor.execute(f"SELECT sgroup FROM {self.table_alarmedsensor.table} WHERE partition_id  = ? ", (partition_id,))
        rows = self.cursor.fetchall()

        for row in rows:
            alarm_type.append(row[0])

        return alarm_type

    def clear_db(self) -> None:
        for table in self._table_array:
            table.clear()

    def get_table(self, uri: str) -> QolsysTable | None:
        for table in self._table_array:
            if uri == table.uri:
                return table

        return None

    def load_db(self, database: Any | None) -> None:
        # Check before clearing: an empty database would delete every zone, partition and device
        if not database:
            LOGGER.error("Loading Database Error, No Data Provided")
            return

        self.clear_db()

        for uri in database:
            table = self.get_table(uri.get("uri", ""))

            if table is None:
                LOGGER.error("Please Report")
                LOGGER.error("Loading Unknown databse URI")
                LOGGER.error(uri)
                continue

            for u in uri.get("resultSet", ""):
                table.insert(data=u)
