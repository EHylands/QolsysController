from .table import QolsysTable  # noqa: INP001


class QolsysTablePgmOutputs(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.PgmOutputsContentProvider/pgm_outputs"
    _table = "pgm_outputs"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "w2w_zoneID",
        "pgm_number",
        "name",
        "state",
    ]
