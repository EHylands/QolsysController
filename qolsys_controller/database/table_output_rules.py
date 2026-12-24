from .table import QolsysTable  # noqa: INP001


class QolsysTableOutputRules(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.OutputRulesContentProvider/output_rules"
    _table = "output_rules"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "output_type",
        "outputID",
        "trigger_category",
        "triggerID",
        "trigger_status",
        "action_state",
        "action_behvaior",
        "timer_option",
    ]
