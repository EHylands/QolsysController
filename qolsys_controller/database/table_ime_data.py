from .table import QolsysTable  # noqa: INP001


class QolsysTableImeData(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.ImeDataContentProvider/ime_data"
    _table = "ime_data"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
    ]
