from .table import QolsysTable  # noqa: INP001


class QolsysTableCountryLocale(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.CountryLocaleContentProvider/country_locale"
    _table = "country_locale"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "country",
        "language",
        "alpha2_code",
        "language_code",
        "date_format_enum",
        "hour_format",
        "temp_format",
        "is_active",
        "date_separator",
        "zwave_region_frequency_code",
        "zwave_region_frequency",
        "zwave_region_prop_values",
    ]
