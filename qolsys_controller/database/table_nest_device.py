from .table import QolsysTable  # noqa: INP001


class QolsysTableNestDevice(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.NestDeviceContentProvider/nest_device"
    _table = "nest_device"
    _abort_on_error = False
    _implemented = False
    _report_new_columns = True

    _columns = [
        "_id",
    ]
