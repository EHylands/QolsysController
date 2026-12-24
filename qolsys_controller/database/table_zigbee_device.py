from .table import QolsysTable  # noqa: INP001


class QolsysTableZigbeeDevice(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.ZigbeeDeviceContentProvider/zigbee_device"
    _table = "zigbee_device"
    _implemented = True
    _abort_on_error = False
    _report_new_columns = True

    _columns = [
        "_id",
    ]
