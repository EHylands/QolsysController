from .table import QolsysTable  # noqa: INP001


class QolsysTableIqRouterUserDevice(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.IQRouterUserDeviceContentProvider/iqrouter_user_device_table"
    _table = "iqrouter_user_device_table"
    _abort_on_error = False
    _implemented = False
    _report_new_columns = True

    _columns = [
        "_id",
    ]
