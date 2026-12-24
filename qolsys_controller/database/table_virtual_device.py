from .table import QolsysTable  # noqa: INP001


class QolsysTableVirtualDevice(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.VirtualDeviceContentProvider/virtual_device"
    _table = "virtual_device"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "device_id",
        "name",
        "type",
        "func_list",
        "create_time",
        "created_by",
        "update_time",
        "updated_by",
        "device_zone_list",
    ]
