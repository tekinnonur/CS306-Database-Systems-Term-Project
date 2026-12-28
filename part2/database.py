"""MySQL access with the read-only account.

- read_schema(): CREATE TABLE statements of every table (given to the agent)
- run_select():  executes a query that already passed sql_guard.check_select()
Each call opens its own connection and closes it afterwards.
"""
import datetime
import decimal

import mysql.connector
from mysql.connector import errorcode

MAX_ROWS = 1000            # rows shown in the results table
MAX_EXECUTION_MS = 15000   # MySQL stops a SELECT that runs longer than this

# errors that mean "could not reach / log in to the database"
_CONNECTION_ERRNOS = {
    2003, 2005, 2006, 2013, 2055,            # server not reachable / lost connection
    errorcode.ER_ACCESS_DENIED_ERROR,        # 1045 wrong user or password
    errorcode.ER_BAD_DB_ERROR,               # 1049 unknown database
    errorcode.ER_DBACCESS_DENIED_ERROR,      # 1044 no access to database
}


class DatabaseError(Exception):
    """Error with a message that can be shown to the user."""

    def __init__(self, message, kind="query"):
        super().__init__(message)
        self.message = message
        self.kind = kind            # "connection" or "query"


def _to_json(value):
    """Convert MySQL values so they can be sent to the browser."""
    if value is None or isinstance(value, (int, float, str, bool)):
        return value
    if isinstance(value, decimal.Decimal):
        return float(value) if value != value.to_integral_value() else int(value)
    if isinstance(value, (datetime.date, datetime.datetime, datetime.time)):
        return value.isoformat(sep=" ") if isinstance(value, datetime.datetime) else value.isoformat()
    if isinstance(value, datetime.timedelta):
        return str(value)
    if isinstance(value, (bytes, bytearray)):
        return value.decode("utf-8", errors="replace")
    return str(value)


class Database:
    def __init__(self, host, port, user, password, database):
        self.config = dict(host=host, port=port, user=user, password=password,
                           database=database, connection_timeout=5, autocommit=False,
                           charset="utf8mb4", use_unicode=True)
        self.name = database

    # ------------------------------------------------------------ helpers
    def _connect(self):
        try:
            return mysql.connector.connect(**self.config)
        except mysql.connector.Error as err:
            if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
                msg = ("Could not log in to MySQL: wrong database user or password. "
                       "Check the settings section of main.py.")
            elif err.errno == errorcode.ER_BAD_DB_ERROR:
                msg = f"Database '{self.name}' does not exist. Run database.sql first."
            elif err.errno == errorcode.ER_DBACCESS_DENIED_ERROR:
                msg = f"The database user has no access to '{self.name}'."
            else:
                msg = ("Could not connect to MySQL. Is the MySQL server running? "
                       f"({getattr(err, 'msg', err)})")
            raise DatabaseError(msg, kind="connection") from err

    # ------------------------------------------------------------ schema
    def read_schema(self):
        """Return the CREATE TABLE statement of every table, as one text."""
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute("SHOW FULL TABLES WHERE Table_type = 'BASE TABLE'")
            tables = [row[0] for row in cur.fetchall()]
            parts = []
            for table in tables:
                cur.execute(f"SHOW CREATE TABLE `{table}`")
                create = cur.fetchone()[1]
                # the AUTO_INCREMENT counter and engine options are noise for the agent
                create = create.split("\n) ENGINE")[0] + "\n);"
                parts.append(create)
            return "\n\n".join(parts)
        except mysql.connector.Error as err:
            raise DatabaseError(f"Could not read the database schema: {err.msg}") from err
        finally:
            conn.close()

    # ------------------------------------------------------------ run
    def run_select(self, sql):
        """Execute a checked SELECT inside a READ ONLY transaction.

        Returns {"columns": [...], "rows": [[...]], "row_count": n, "truncated": bool}.
        """
        conn = self._connect()
        try:
            cur = conn.cursor()
            try:
                cur.execute(f"SET SESSION max_execution_time = {MAX_EXECUTION_MS}")
            except mysql.connector.Error:
                pass  # MariaDB / older servers: not essential
            cur.execute("START TRANSACTION READ ONLY")
            cur.execute(sql)
            if cur.description is None:   # should not happen after the guard
                raise DatabaseError("The statement did not return a result table.")
            columns = [d[0] for d in cur.description]
            rows = cur.fetchmany(MAX_ROWS + 1)
            truncated = len(rows) > MAX_ROWS
            rows = rows[:MAX_ROWS]
            if truncated:
                cur.fetchall()   # discard the rest of the result
            return {
                "columns": columns,
                "rows": [[_to_json(v) for v in row] for row in rows],
                "row_count": len(rows),
                "truncated": truncated,
            }
        except mysql.connector.Error as err:
            if err.errno in _CONNECTION_ERRNOS:
                raise DatabaseError(f"Lost the connection to MySQL: {err.msg}",
                                    kind="connection") from err
            if err.errno == errorcode.ER_TABLEACCESS_DENIED_ERROR:   # 1142
                raise DatabaseError("The read-only database account is not allowed to do this. "
                                    f"MySQL said: {err.msg}") from err
            if err.errno == 3024:   # max_execution_time exceeded
                raise DatabaseError("The query took too long and was stopped.") from err
            raise DatabaseError(f"MySQL error {err.errno}: {err.msg}") from err
        finally:
            try:
                conn.rollback()     # read-only anyway; never keep anything
            finally:
                conn.close()
