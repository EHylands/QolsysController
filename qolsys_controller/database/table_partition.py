from .table import QolsysTable  # noqa: INP001


class QolsysTablePartition(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.PartitionContentProvider/partition"
    _table = "partition"
    _abort_on_error = True
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "name",
        "devices",
    ]
