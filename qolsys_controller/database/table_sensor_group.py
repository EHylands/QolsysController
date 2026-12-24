from .table import QolsysTable  # noqa: INP001


class QolsysTableSensorGroup(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.SensorGroupContentProvider/sensor_group"  # ?
    _table = "sensor_group"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "GROUPNAME",
        "ACTIVEARMINGMODE",
    ]
