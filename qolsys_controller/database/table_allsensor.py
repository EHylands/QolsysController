from .table import QolsysTable  # noqa: INP001


class QolsysTableAllSensor(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.AllSensorsContentProvider/all_sensor"
    _table = "all_sensor"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
    ]
