"""Plain SQLite for tests and local work, held to the same limits as a Durable Object."""
import sqlite3

from django.db.backends.sqlite3 import base

from ..common import MAX_PARAMS, DatabaseFeatures, prepare
from ..common import DatabaseOperations as CommonOperations


class DatabaseOperations(CommonOperations):
    def sql_flush(self, style, tables, *, reset_sequences=False, allow_cascade=False):
        # Only test cleanup flushes; append-only guards come back through post_migrate.
        from cloudflare.guards import drop
        drop(self.connection)
        return super().sql_flush(style, tables, reset_sequences=reset_sequences, allow_cascade=allow_cascade)


class Cursor(sqlite3.Cursor):
    def execute(self, query, params=None):
        return super().execute(*prepare(query, params))

    def executemany(self, query, param_list):
        for params in param_list:
            self.execute(query, params)
        return self


class DatabaseWrapper(base.DatabaseWrapper):
    ops_class = DatabaseOperations
    features_class = DatabaseFeatures

    def get_new_connection(self, conn_params):
        # Django's Python SQL functions are left out on purpose: Cloudflare does not have them.
        connection = sqlite3.connect(**conn_params)
        connection.execute('PRAGMA foreign_keys = ON')
        connection.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, MAX_PARAMS)
        connection.setlimit(sqlite3.SQLITE_LIMIT_LIKE_PATTERN_LENGTH, 50)
        connection.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 100_000)
        return connection

    def create_cursor(self, name=None):
        return self.connection.cursor(factory=Cursor)
