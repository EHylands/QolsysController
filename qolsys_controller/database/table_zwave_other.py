from .table import QolsysTable  # noqa: INP001


class QolsysTableZwaveOther(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.ZwaveOtherDeviceContentProvider/zwave_other"
    _table = "zwave_other"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "created_date",
        "capabilities",
        "device_name",
        "device_params_1",
        "device_params_2",
        "endpoint",
        "last_updated_date",
        "node_id",
        "node_type",
        "opr",
        "paired_status",
        "partition_id",
        "status",
        "version",
    ]
