from .table import QolsysTable  # noqa: INP001


class QolsysTableAutomation(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.AutomationDeviceContentProvider/automation"
    _table = "automation"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "virtual_node_id",
        "version",
        "opr",
        "partition_id",
        "end_point",
        "extras",
        "is_autolocking_enabled",
        "device_type",
        "endpoint_secure_cmd_classes",
        "automation_id",
        "device_name",
        "protocol",
        "node_battery_level_value",
        "state",
        "last_updated_date",
        "manufacturer_id",
        "endpoint_cmd_classes",
        "device_id",
        "nodeid_cmd_classes",
        "is_device_hidden",
        "nodeid_secure_cmd_classes",
        "created_date",
        "status",
        "smart_energy_optimizer",
        "linked_security_zone",
    ]
