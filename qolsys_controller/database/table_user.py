from .table import QolsysTable  # noqa: INP001


class QolsysTableUser(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.UserContentProvider/user"
    _table = "user"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "username",
        "userPin",
        "expirydate",
        "usertype",
        "userid",
        "lastname",
        "check_in",
        "hash_user",
        "updated_date",
        "updated_by",
        "created_date",
        "created_by",
        "user_permissions",
        "door_locks",
        "active_duration_type",
        "active",
        "start_date",
        "tag_flag",
        "check_in_time",
        "user_feature1",
        "user_feature2",
    ]
