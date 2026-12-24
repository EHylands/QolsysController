from .table import QolsysTable  # noqa: INP001


class QolsysCameraRequest(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.CameraRequestContentProvider/camerarequest"
    _table = "camerarequest"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "request_id",
        "type",
        "description",
        "name",
        "file_type",
        "create_time",
        "update_time",
        "source",
        "event_index",
        "short_id",
        "user_id",
        "zone_id",
        "camera_source",
        "imageId",
    ]
