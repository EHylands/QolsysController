from .table import QolsysTable  # noqa: INP001


class QolsysTableIqRouterNetworkConfig(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.IQRouterNetworkConfigContentProvider/iqrouter_network_config_table"
    _table = "iqrouter_network_config_table"
    _abort_on_error = False
    _implemented = False
    _report_new_columns = True

    _columns = [
        "_id",
    ]
