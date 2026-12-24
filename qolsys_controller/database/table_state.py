from .table import QolsysTable  # noqa: INP001


class QolsysTableState(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.StateContentProvider/state"
    _table = "state"
    _abort_on_error = True
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "name",
        "value",
        "extraparams",
    ]
