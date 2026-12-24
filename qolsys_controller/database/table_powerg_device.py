from .table import QolsysTable  # noqa: INP001


class QolsysTablePowerGDevice(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.PowerGDeviceContentProvider/powerg_device"
    _table = "powerg_device"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "avg_link_quality",
        "battery_voltage",
        "capabilities",
        "dealer_code",
        "extras",
        "firmware_version",
        "led",
        "light",
        "link_quality",
        "link_status",
        "longID",
        "manufacturing_id",
        "notification_period",
        "opr",
        "parent_node",
        "partition_id",
        "radio_id",
        "radio_version",
        "shortID",
        "status_data",
        "supported_type",
        "temperature",
        "version",
        "writeable_capabilities",
    ]
