from .table import QolsysTable  # noqa: INP001


class QolsysTableHeatMap(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.HeatMapContentProvider/heat_map"
    _table = "heat_map"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "userid",
        "fragment_id",
        "element_id",
        "count",
        "time_stamp",
    ]
