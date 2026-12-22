"""Django backend for the SQLite inside a Durable Object, with real transactions.

SQL BEGIN/SAVEPOINT are refused there, so each atomic() block is one storage.transaction()
closure kept open until the block ends. Closures nest, so inner rollbacks work too.
The entry point runs one request at a time (see cloudflare/worker/index.py).
"""
import asyncio
import sqlite3
from decimal import Decimal

from django.db.backends.sqlite3 import base
from django.db.backends.sqlite3.schema import DatabaseSchemaEditor as SQLiteSchemaEditor

from cloudflare import runtime
from cloudflare.runtime import as_bytes

from ..common import DatabaseFeatures as CommonFeatures
from ..common import DatabaseOperations, prepare


class Transaction:
    def __init__(self):
        from pyodide.ffi import create_proxy, run_sync
        loop = asyncio.get_event_loop()
        started, self._finish = loop.create_future(), loop.create_future()

        async def closure(txn):
            started.set_result(None)
            if not await self._finish:
                txn.rollback()

        self._proxy = create_proxy(closure)
        self._outer = asyncio.ensure_future(runtime.state.storage.transaction(self._proxy))
        self.open = True
        run_sync(started)

    def end(self, commit):
        from pyodide.ffi import run_sync
        if not self.open:
            return
        self.open = False
        self._finish.set_result(commit)
        try:
            run_sync(self._outer)
        finally:
            self._proxy.destroy()


def _to_js(value):
    from pyodide.ffi import jsnull, to_js
    if value is None:
        return jsnull
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (bytes, bytearray, memoryview)):
        return to_js(bytes(value))
    if isinstance(value, Decimal):
        return str(value)
    return value


def _from_js(value):
    from pyodide.ffi import jsnull
    if value is jsnull or value is None:
        return None
    if isinstance(value, (int, float, str)):
        return value
    return as_bytes(value)


class Cursor:
    arraysize = 100

    def __init__(self):
        self._rows, self.rowcount, self.lastrowid, self.description = iter(()), -1, None, None

    def execute(self, query, params=None):
        query, params = prepare(query, params)
        sql = runtime.state.storage.sql
        try:
            result = sql.exec(query, *(_to_js(value) for value in params))
            names = list(result.columnNames)
            rows = [tuple(_from_js(value) for value in row) for row in result.raw().toArray()]
            self.description = [(name, None, None, None, None, None, None) for name in names] or None
            self.rowcount = -1
            if query.lstrip()[:6].upper() in ('INSERT', 'UPDATE', 'DELETE'):
                self.rowcount = sql.exec('SELECT changes()').raw().toArray()[0][0]
        except Exception as exc:
            text = str(exc)
            if 'SQLITE_CONSTRAINT' in text:
                raise sqlite3.IntegrityError(text) from None
            if type(exc).__name__ == 'JsException':
                raise sqlite3.OperationalError(text) from None
            raise
        self._rows = iter(rows)
        return self

    def executemany(self, query, param_list):
        for params in param_list:
            self.execute(query, params)
        return self

    def fetchone(self):
        return next(self._rows, None)

    def fetchmany(self, size=None):
        from itertools import islice
        return list(islice(self._rows, size or self.arraysize))

    def fetchall(self):
        return list(self._rows)

    def __iter__(self):
        return self._rows

    def close(self):
        self._rows = iter(())


class Connection:
    def __init__(self):
        self.transaction = None

    def cursor(self):
        return Cursor()

    def _end(self, commit):
        transaction, self.transaction = self.transaction, None
        if transaction:
            transaction.end(commit)

    def commit(self):
        self._end(True)

    def rollback(self):
        self._end(False)

    def close(self):
        self._end(False)


class DatabaseFeatures(CommonFeatures):
    can_clone_databases = False


class DatabaseSchemaEditor(SQLiteSchemaEditor):
    def __enter__(self):
        # Foreign keys cannot be switched off here; they are checked when the migration commits.
        result = super(SQLiteSchemaEditor, self).__enter__()
        self.connection.cursor().execute('PRAGMA defer_foreign_keys = ON')
        return result

    def __exit__(self, exc_type, exc_value, traceback):
        return super(SQLiteSchemaEditor, self).__exit__(exc_type, exc_value, traceback)


class DatabaseWrapper(base.DatabaseWrapper):
    ops_class = DatabaseOperations
    features_class = DatabaseFeatures
    SchemaEditorClass = DatabaseSchemaEditor

    def get_connection_params(self):
        return {}

    def get_new_connection(self, conn_params):
        self._savepoints = {}
        return Connection()

    def get_database_version(self):
        return (3, 45)

    def create_cursor(self, name=None):
        return self.connection.cursor()

    def _set_autocommit(self, autocommit):
        pass

    def _start_transaction_under_autocommit(self):
        self.connection.transaction = Transaction()

    def _savepoint(self, sid):
        self._savepoints[sid] = Transaction()

    def _savepoint_rollback(self, sid):
        self._savepoints[sid].end(False)

    def _savepoint_commit(self, sid):
        self._savepoints.pop(sid).end(True)

    def is_usable(self):
        return True

    def close(self):
        # Closing between requests costs nothing, but never drop an open atomic block.
        if not self.in_atomic_block:
            super().close()
