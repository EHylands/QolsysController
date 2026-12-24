from .table import QolsysTable  # noqa: INP001


class QolsysTableDoorLock(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.DoorLocksContentProvider/doorlock"
    _table = "doorlock"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "capabilities",
        "version",
        "opr",
        "partition_id",
        "doorlock_name",
        "status",
        "node_id",
        "created_by",
        "created_date",
        "updated_by",
        "last_updated_date",
        "remote_arming",
        "keyfob_arming",
        "panel_arming",
        "endpoint",
        "paired_status",
        "configuration",
    ]
