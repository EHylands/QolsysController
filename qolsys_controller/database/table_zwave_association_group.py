from .table import QolsysTable  # noqa: INP001


class QolsysTableZwaveAssociationGroup(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.ZwaveAssociationGroupContentProvider/zwave_association_group"
    _table = "zwave_association_group"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "group_name",
        "associated_nodes",
        "group_id",
        "created_date",
        "last_updated_date",
        "group_command_class",
        "max_supported_nodes",
        "node_id",
        "endpoint",
    ]
