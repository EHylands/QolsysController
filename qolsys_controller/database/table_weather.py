from .table import QolsysTable  # noqa: INP001


class QolsysTableWeather(QolsysTable):
    _uri = "content://com.qolsys.qolsysprovider.ForecastWeatherContentProvider/weather"
    _table = "weather"
    _abort_on_error = False
    _implemented = True
    _report_new_columns = True

    _columns = [
        "_id",
        "version",
        "opr",
        "partition_id",
        "high_temp",
        "low_temp",
        "day_of_week",
        "condition",
        "icon",
        "precipitation",
        "current_weather_date",
    ]
