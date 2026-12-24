from .table import QolsysTable  # noqa: INP001


class QolsysTableSmartSocket(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.SmartSocketsContentProvider/smartsocket"
    _table = "smartsocket"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "created_by",
        "created_date",
        "last_updated_date",
        "node_id",
        "paired_status",
        "power_usage",
        "status",
        "updated_by",
        "socket_id",
        "socket_name",
        "current_usagevoltage_usage",
    ]
