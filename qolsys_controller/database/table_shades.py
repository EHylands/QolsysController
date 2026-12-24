from .table import QolsysTable  # noqa: INP001


class QolsysTableShades(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.ShadesContentProvider/shades"
    _table = "shades"
    _abort_on_error = False
    _implemented = False
    _report_new_columns = True

    _columns = [
        "_id",
    ]
