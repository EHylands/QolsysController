from .table import QolsysTable  # noqa: INP001


class QolsysTableQolsysSettings(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.QolsysSettingsProvider/qolsyssettings"
    _table = "qolsyssettings"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "name",
        "value",
    ]
