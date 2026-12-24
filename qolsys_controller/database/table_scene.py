from .table import QolsysTable  # noqa: INP001


class QolsysTableScene(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.SceneContentProvider/scene"
    _table = "scene"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "scene_id",
        "name",
        "icon",
        "color",
        "flags",
        "ack",
        "create_time",
        "created_by",
        "update_time",
        "updated_by",
    ]
