from .table import QolsysTable  # noqa: INP001


class QolsysTableHistory(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.HistoryContentProvider/history"
    _table = "history"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = False

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "device",
        "events",
        "time",
        "ack",
        "type",
        "feature1",
        "feature2",
        "device_id",
        # "history_bulk_insert",
        "Partition",
        # "History_Device_Names_List",
        # "History Bypass Event",
    ]
