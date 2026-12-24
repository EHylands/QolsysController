from .table import QolsysTable  # noqa: INP001


class QolsysTableDimmerLight(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.DimmerLightsContentProvider/dimmerlight"
    _table = "dimmerlight"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "dimmer_name",
        "status",
        "node_id",
        "level",
        "created_by",
        "created_date",
        "updated_by",
        "last_updated_date",
        "endpoint",
        "power_details",
        "paired_status",
    ]
