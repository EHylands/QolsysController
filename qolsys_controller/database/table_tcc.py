from .table import QolsysTable  # noqa: INP001


class QolsysTableTcc(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.TccContentProvider/tcc"
    _table = "tcc"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "tableName",
        "counter",
    ]
