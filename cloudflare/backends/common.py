"""SQL shared by the local SQLite and Durable Object backends.

A Durable Object has no Python SQL functions, takes at most 100 bound parameters and 50-byte
LIKE patterns. Everything here stays inside those limits.
"""
import json

from django.db import NotSupportedError
from django.db.backends.sqlite3.base import FORMAT_QMARK_REGEX
from django.db.backends.sqlite3.features import DatabaseFeatures as SQLiteFeatures
from django.db.backends.sqlite3.operations import DatabaseOperations as SQLiteOperations
from django.db.models.lookups import Contains, IContains

MAX_PARAMS = 100
DATE_PARTS = {'year': (1, 4), 'month': (6, 2), 'day': (9, 2)}
TASHKENT = "'+5 hours'"  # No daylight saving time.


def prepare(query, params):
    """Django placeholders to SQLite ones; long lists travel as one JSON parameter."""
    if params is None:
        return query, ()
    params = tuple(params)
    if len(params) <= MAX_PARAMS:
        return FORMAT_QMARK_REGEX.sub('?', query).replace('%%', '%'), params
    packed, blobs, places = [], [], []
    for value in params:
        if isinstance(value, (bytes, bytearray, memoryview)):
            blobs.append(value)
            places.append(f'?{len(blobs) + 1}')
        else:
            packed.append(value if value is None or isinstance(value, (int, float, str)) else str(value))
            places.append(f"json_extract(?1, '$[{len(packed) - 1}]')")
    if len(blobs) >= MAX_PARAMS:
        raise NotSupportedError('Too many binary parameters in one query.')
    values = iter(places)
    query = FORMAT_QMARK_REGEX.sub(lambda match: next(values), query).replace('%%', '%')
    return query, (json.dumps(packed, ensure_ascii=False), *blobs)


class DatabaseFeatures(SQLiteFeatures):
    max_query_params = MAX_PARAMS


class DatabaseOperations(SQLiteOperations):
    def bulk_batch_size(self, fields, objs):
        return max(1, MAX_PARAMS // max(1, len(fields)))

    def last_executed_query(self, cursor, sql, params):
        return sql  # Never put pupils' data into query logs.

    def _unsupported(self, *args, **kwargs):
        raise NotSupportedError('This SQL function is not available on Cloudflare.')

    datetime_extract_sql = date_trunc_sql = datetime_trunc_sql = time_trunc_sql = _unsupported
    time_extract_sql = datetime_cast_time_sql = format_for_duration_arithmetic = _unsupported

    def date_extract_sql(self, lookup_type, sql, params):
        if lookup_type not in DATE_PARTS:
            self._unsupported()
        start, length = DATE_PARTS[lookup_type]
        return f'CAST(substr({sql}, {start}, {length}) AS INTEGER)', params

    def datetime_cast_date_sql(self, sql, params, tzname):
        if tzname != 'Asia/Tashkent':
            self._unsupported()
        return f'date({sql}, {TASHKENT})', params


def _instr(lookup, compiler, connection, fold):
    left, left_params = lookup.process_lhs(compiler, connection)
    if not lookup.rhs_is_direct_value():
        return lookup.as_sql(compiler, connection)
    if fold:
        return f'instr(lower({left}), lower(%s)) > 0', [*left_params, lookup.rhs]
    return f'instr({left}, %s) > 0', [*left_params, lookup.rhs]


# LIKE is limited to 50 bytes on Cloudflare, shorter than many full names.
Contains.as_sqlite = lambda self, compiler, connection, **extra: _instr(self, compiler, connection, False)
IContains.as_sqlite = lambda self, compiler, connection, **extra: _instr(self, compiler, connection, True)
