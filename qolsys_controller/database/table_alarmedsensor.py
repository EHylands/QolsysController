from .table import QolsysTable  # noqa: INP001


class QolsysTableAlarmedSensor(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.AlarmedSensorProvider/alarmedsensor"
    _table = "alarmedsensor"
    _abort_on_error = True
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "partition_id",
        "silenced",
        "zone_id",
        "sgroup",
        "action",
        "timed_out",
        "type",
        "priority",
        "aseb_type",
        "alarm_time",
        "version",
        "opr",
    ]
