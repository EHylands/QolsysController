from .table import QolsysTable  # noqa: INP001


class QolsysTableDashboardMsgs(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.DashboardMessagesContentProvider/dashboard_msgs"
    _table = "dashboard_msgs"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "msg_id",
        "title",
        "description",
        "received_time",
        "start_time",
        "end_time",
        "read",
        "mime_type",
        "type",
    ]
