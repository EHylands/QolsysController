from .table import QolsysTable  # noqa: INP001


class QolsysTableMasterSlave(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.MasterSlaveContentProvider/master_slave"
    _table = "master_slave"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "zone_id",
        "ip_address",
        "mac_address",
        "device_type",
        "created_by",
        "created_date",
        "updated_by",
        "last_updated_date",
        "status",
        "device_name",
        "last_updated_iq_remote_checksum",
        "software_version",
        "upgrade_status",
        "name",
        "bssid",
        "ssid",
        "dhcpInfo",
        "topology",
        "reboot_reason",
        "field_remote_camera_streaming",
    ]
