from .table import QolsysTable  # noqa: INP001


class QolsysTableYaleAuthIds(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.YaleAuthIdsProvider/yale_auth_ids"
    _table = "yale_auth_ids"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
    ]
