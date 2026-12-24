from .table import QolsysTable  # noqa: INP001


class QolsysTableEuEvent(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.EUEventContentProvider/eu_event"
    _table = "eu_event"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "history_id",
        "device_id",
        "device",
        "events",
        "time",
        "ack",
        "type",
        "feature2",
    ]
