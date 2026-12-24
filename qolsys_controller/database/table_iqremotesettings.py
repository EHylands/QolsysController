from .table import QolsysTable  # noqa: INP001


class QolsysTableIqRemoteSettings(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.IQRemoteSettingsContentProvider/iqremotesettings"
    _table = "iqremotesettings"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "zone_id",
        "mac_address",
        "name",
        "value",
    ]
