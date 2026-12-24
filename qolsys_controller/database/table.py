import logging
import sqlite3
from typing import Any

from qolsys_controller.errors import QolsysSqlError

LOGGER = logging.getLogger(__name__)


class QolsysTable:
    """A panel table. Subclasses only declare the attributes below; the first column is the primary key."""

    _uri: str = ""
    _table: str = ""
    _columns: list[str] = []
    _abort_on_error: bool = False
    _implemented: bool = False
    _report_new_columns: bool = True

    def __init__(self, db: sqlite3.Connection, cursor: sqlite3.Cursor) -> None:
        self._db: sqlite3.Connection = db
        self._cursor: sqlite3.Cursor = cursor
        self._create_table()

    @property
    def uri(self) -> str:
        return self._uri

    @property
    def table(self) -> str:
        return self._table

    def _create_table(self) -> None:
        if not self._columns:
            msg = "The column list must not be empty."
            raise ValueError(msg)

        primary_key = self._columns[0]
        other_columns = self._columns[1:]

        # Column names are quoted because some contain spaces
        column_defs = [f'"{primary_key}" TEXT PRIMARY KEY']
        column_defs += [f'"{col}" TEXT' for col in other_columns]

        self._execute(f"CREATE TABLE {self._table} ({', '.join(column_defs)})")

    def _execute(self, query: str, params: list[Any] | None = None, **context: Any) -> None:
        """Run and commit a write query. SQL errors are logged, and raised only if the table aborts on error."""
        try:
            self._cursor.execute(query, params or [])
            self._db.commit()

        except sqlite3.Error as err:
            error = QolsysSqlError({"table": self.table, "query": query, "columns": self._columns, **context})

            if self._abort_on_error:
                raise error from err

    @staticmethod
    def _selection_arguments(selection: str | None, selection_argument: list[str] | str | None) -> list[str]:
        # selection: 'zone_id=?, partition_id=?'
        # Firmware 4.4.1: selection_argument: '[3,1]'
        # Firmware 4.6.1: selection_argument: ['3','1']

        # Query has no ? , do not pass arguments
        if not selection or "?" not in selection or selection_argument is None:
            return []

        # Firmware 4.4.1: selection_argument is sent as a string and needs to be converted to an array
        if isinstance(selection_argument, str):
            return [item.strip() for item in selection_argument.strip("[]").split(",")]

        return selection_argument

    def clear(self) -> None:
        self._execute(f"DELETE from {self.table}")

    def apply(self, op: str, data: dict[str, Any]) -> bool:
        """Apply a panel dbChanged message to the table. Returns False if the operation is unknown."""
        values = data.get("contentValues") or {}
        selection, args = data.get("selection"), data.get("selectionArgs")
        match op:
            case "insert":
                self.insert(values)
            case "update":
                self.update(selection, args, values)
            case "delete":
                self.delete(selection, args)
            case _:
                LOGGER.error("PLEASE REPORT: Unknown database operation: %s (table: %s)", op, self.table)
                LOGGER.debug(data)
                return False

        return True

    def insert(self, data: dict[str, str]) -> None:
        if not self._implemented and data is not None:
            LOGGER.warning("New Table format: %s", self.uri)
            LOGGER.warning("Table: %s", self.table)
            LOGGER.warning(data)
            LOGGER.warning("Please Report")
            return

        # Select only known columns
        full_data: dict[str, str | None] = {col: data.get(col, "") for col in self._columns}

        # Rows without a key are stored with NULL, so they never collide with each other
        primary_key = self._columns[0]
        full_data[primary_key] = data.get(primary_key) or None

        new_columns = []
        for key in data:
            if key not in self._columns:
                new_columns.append(key)

        # Warn if new column found in iq2meid database
        if new_columns and self._report_new_columns:
            LOGGER.warning("New column found in iq2meid database")
            LOGGER.warning("Table: %s", self.table)
            LOGGER.warning("New Columns: %s", new_columns)
            LOGGER.warning("Please Report")

        col_str = ", ".join(f'"{col}"' for col in full_data)
        placeholder_str = ", ".join("?" for _ in full_data)

        # If the row already exists, update only the columns received and keep the others
        updates = ", ".join(f'"{col}" = excluded."{col}"' for col in self._columns[1:] if col in data)
        on_conflict = f"DO UPDATE SET {updates}" if updates else "DO NOTHING"

        query = f'INSERT INTO {self.table} ({col_str}) VALUES ({placeholder_str}) ON CONFLICT("{primary_key}") {on_conflict}'
        self._execute(query, list(full_data.values()))

    def update(
        self, selection: str | None, selection_argument: list[str] | str | None, content_value: dict[str, str] | None
    ) -> None:
        full_data = {}
        new_columns = []

        # Separate valid and unknown columns
        if content_value is not None:
            for key, value in content_value.items():
                if key in self._columns:
                    full_data[key] = value
                else:
                    new_columns.append(key)

        # Warn for unknown columns
        if new_columns and self._report_new_columns:
            LOGGER.warning("New column found in iq2meid database")
            LOGGER.warning("Table: %s", self.table)
            LOGGER.warning("New Columns: %s", new_columns)
            LOGGER.warning("Please Report")

        if not full_data:
            LOGGER.debug("Table %s: update without any known column, skipping", self.table)
            return

        set_clause = ", ".join([f'"{key}" = ?' for key in full_data])
        set_values = list(full_data.values())

        query = f"UPDATE {self.table} SET {set_clause}"
        if selection:
            query += f" WHERE {selection}"

        arguments = self._selection_arguments(selection, selection_argument)
        self._execute(
            query, set_values + arguments, content_value=content_value, selection=selection, selection_argument=arguments
        )

    def delete(self, selection: str | None, selection_argument: list[str] | str | None) -> None:
        if not selection:
            self.clear()
            return

        arguments = self._selection_arguments(selection, selection_argument)
        self._execute(
            f"DELETE FROM {self.table} WHERE {selection}", arguments, selection=selection, selection_argument=arguments
        )
