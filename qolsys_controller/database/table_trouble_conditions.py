from .table import QolsysTable  # noqa: INP001


class QolsysTableTroubleConditions(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.TroubleConditionsContentProvider/trouble_conditions"
    _table = "trouble_conditions"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "device_id",
        "device_name",
        "trouble_condition",
        "status",
        "time",
    ]
