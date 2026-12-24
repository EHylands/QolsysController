from .table import QolsysTable  # noqa: INP001


class QolsysTableSensor(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.SensorContentProvider/sensor"
    _table = "sensor"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "ac_status",
        "sensorid",
        "sensortype",
        "sensorname",
        "sensorgroup",
        "chimetype",
        "sensorstatus",
        "time",
        "sensorstate",
        "sensortts",
        "zoneid",
        "frame_id",
        "zone_alarm_type",
        "zone_equipment_code",
        "zone_physical_type",
        "zone_type",
        "zone_rf_sensor",
        "zone_supervised",
        "zone_two_way_voice_enabled",
        "zone_reporting_enabled",
        "zone_feature1",
        "zone_feature2",
        "zone_feature3",
        "battery_status",
        "created_date",
        "created_by",
        "updated_date",
        "updated_by",
        "frame_count",
        "frame_type",
        "current_capability",
        "shortID",
        "diag_24hr",
        "allowdisarming",
        "device_capability",
        "sub_type",
        "signal_source",
        "powerg_manufacture_id",
        "parent_node",
        "latestdBm",
        "averagedBm",
        "serial_number",
        "secondary_panel_mac_address",
        "extras",
        "allowspeaker",
        "firmware_version",
        "radio_version",
        "radio_id",
    ]
