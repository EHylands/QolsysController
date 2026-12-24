from .table import QolsysTable  # noqa: INP001


class QolsysTableZwaveHistory(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.ZDeviceHistoryContentProvider/zwave_history"
    _table = "zwave_history"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = False

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "node_id",
        "device_name",
        "source",
        "event",
        "request",
        "response",
        "created_date",
        "updated_date",
        "last_updated_by",
        "field_type",
        "ack",
        "protocol",
    ]
