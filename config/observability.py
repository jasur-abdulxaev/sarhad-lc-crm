"""Minimal operational telemetry with explicit field allowlists."""

import json
import logging
import os
import re
from datetime import datetime, timezone
from ipaddress import ip_address
from pathlib import PurePosixPath
from time import monotonic
from uuid import uuid4


logger = logging.getLogger('sarhad.telemetry')
METHODS = {'GET', 'HEAD', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'}
IDENTIFIER = re.compile(r'[A-Za-z_][A-Za-z0-9_.]{0,119}')


def name(value, default):
    return value if isinstance(value, str) and IDENTIFIER.fullmatch(value) else default


def scrub_sentry(event, hint):
    values = []
    for exception in event.get('exception', {}).get('values', []):
        frames = []
        for frame in exception.get('stacktrace', {}).get('frames', [])[-30:]:
            filename = PurePosixPath(str(frame.get('filename', '')).replace('\\', '/')).name
            frames.append({'filename': name(filename, 'unknown'),
                           'function': name(frame.get('function'), 'unknown'),
                           'lineno': frame['lineno'] if type(frame.get('lineno')) is int else 0})
        values.append({'type': name(exception.get('type'), 'Exception'), 'stacktrace': {'frames': frames}})
    if not values:
        return None
    info = {'platform': 'python', 'level': 'error', 'exception': {'values': values}}
    for key in ('event_id', 'timestamp'):
        if key in event:
            info[key] = event[key]
    return info


def configure_sentry():
    if not (dsn := os.environ.get('SENTRY_DSN')):
        return
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(dsn=dsn, default_integrations=False, integrations=[DjangoIntegration()],
                    data_collection={'user_info': False, 'stack_frame_variables': False, 'frame_context_lines': 0},
                    before_send=scrub_sentry, max_request_body_size='never',
                    max_breadcrumbs=0, traces_sample_rate=0.0, trace_propagation_targets=[],
                    auto_session_tracking=False, before_send_log=lambda event, hint: None)


class SecurityFormatter(logging.Formatter):
    """D38: django.security events as allowlisted JSON; no message, path, headers or body."""

    def format(self, record):
        request = getattr(record, 'request', None)
        match = getattr(request, 'resolver_match', None)
        try:
            client = str(ip_address(request.META.get('REMOTE_ADDR', '')))
        except (AttributeError, ValueError):
            client = 'unknown'
        return json.dumps({
            'timestamp': datetime.fromtimestamp(record.created, timezone.utc).isoformat(timespec='milliseconds'),
            'event': 'security',
            'type': name(record.name, 'django.security'),
            'level': name(record.levelname, 'WARNING'),
            'client_ip': client,
            'route': name(match.view_name if match else None, 'unmatched'),
            'status': record.status_code if type(getattr(record, 'status_code', None)) is int else None,
        })


class RequestTelemetryMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = monotonic()
        request_id = uuid4().hex
        response = self.get_response(request)
        response.headers['X-Request-ID'] = request_id
        match = request.resolver_match
        route = match.view_name if match else None
        logger.info(json.dumps({
            'timestamp': datetime.now(timezone.utc).isoformat(timespec='milliseconds'),
            'event': 'http_request',
            'request_id': request_id,
            'method': request.method if request.method in METHODS else 'OTHER',
            'route': name(route, 'unmatched'),
            'status': response.status_code,
            'duration_ms': round((monotonic() - start) * 1000, 2),
        }))
        return response
