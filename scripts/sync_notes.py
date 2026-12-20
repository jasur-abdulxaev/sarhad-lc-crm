"""Mirror verified main status into existing project notes."""

import argparse
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import UUID


PROJECT = 'https://github.com/jasur-abdulxaev/sarhad-lc-crm'
DOCS = ('STATUS', 'PROGRESS', 'DECISIONS', 'ROADMAP')
OPEN_IDS = ('R21', 'R41', 'R42', 'D19')
BEGIN = '<!-- agent:begin id=sarhad-status -->'
END = '<!-- agent:end id=sarhad-status -->'
MANAGED = 'Sarhad LC CRM · agent status'


class SyncError(RuntimeError):
    pass


def git(*args):
    return subprocess.check_output(['git', *args], encoding='utf-8').strip()


def read_status():
    sha = git('rev-parse', 'main')
    if sha != git('rev-parse', 'origin/main'):
        raise SyncError('Local main and origin/main differ.')
    updated = datetime.fromisoformat(git('show', '-s', '--format=%cI', sha)).astimezone(timezone(timedelta(hours=5)))
    documents = {name: git('show', f'{sha}:docs/{name}.md') for name in DOCS}
    found = {}
    for line in documents['STATUS'].splitlines():
        if not line.startswith('| '):
            continue
        columns = [column.strip() for column in line.strip('|').split('|')]
        if len(columns) != 5:
            continue
        key = columns[0].split()[0]
        if key in OPEN_IDS and key not in found:
            found[key] = re.sub(r'[\r\n`<>]', '', columns[2])[:160]
    if set(found) != set(OPEN_IDS):
        raise SyncError('Main status table is missing required gate rows.')
    return sha, updated.date().isoformat(), found


def links(sha):
    return {name: f'{PROJECT}/blob/{sha}/docs/{name}.md' for name in DOCS}


def managed_text(sha, updated, statuses):
    return ('Main ' + sha[:12] + ' · ' + updated + '\n'
            + '\n'.join(f'{key} · {statuses[key]}' for key in OPEN_IDS))


def obsidian(content, dry):
    root = Path(os.environ['OBSIDIAN_VAULT_PATH']).resolve(strict=True)
    note = (root / os.environ.get('OBSIDIAN_PROJECT_NOTE', '02 Loyihalar/Sarhad LC.md')).resolve(strict=True)
    if not note.is_relative_to(root) or note.suffix != '.md':
        raise SyncError('Existing Markdown project note must be inside the vault.')
    original = note.read_bytes()
    source = original.decode('utf-8-sig')
    newline = '\r\n' if '\r\n' in source else '\n'
    if source.count(BEGIN) != source.count(END) or source.count(BEGIN) > 1:
        raise SyncError('Managed note markers conflict.')
    block = (BEGIN + '\n' + content + '\n' + END).replace('\n', newline)
    if BEGIN in source:
        start, stop = source.index(BEGIN), source.index(END) + len(END)
        if stop <= start:
            raise SyncError('Managed note markers are reversed.')
        result = source[:start] + block + source[stop:]
    else:
        result = source + (newline if source.endswith(newline) else newline * 2) + block + newline
    if result == source:
        return 'unchanged'
    if dry:
        return 'would update'
    encoded = result.encode('utf-8-sig' if original.startswith(b'\xef\xbb\xbf') else 'utf-8')
    with tempfile.NamedTemporaryFile(dir=note.parent, delete=False) as handle:
        handle.write(encoded)
        scratch = Path(handle.name)
    try:
        if note.read_bytes() != original:
            raise SyncError('Project note changed during synchronization.')
        scratch.replace(note)
    finally:
        scratch.unlink(missing_ok=True)
    return 'updated'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def notion_request(path, method='GET', payload=None):
    token = os.environ.get('NOTION_TOKEN')
    if not token:
        raise SyncError('NOTION_TOKEN unavailable.')
    request = Request('https://api.notion.com/v1/' + path, method=method,
                      data=json.dumps(payload).encode() if payload is not None else None,
                      headers={'Authorization': 'Bearer ' + token, 'Notion-Version': '2026-03-11',
                               'Content-Type': 'application/json'})
    try:
        with build_opener(NoRedirect()).open(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as exc:
        raise SyncError(f'Notion API HTTP {exc.code}.') from None


def page_id():
    value = os.environ['NOTION_PROJECT_PAGE'].strip().rstrip('/')
    if '://' in value:
        url = urlsplit(value)
        if url.scheme != 'https' or url.hostname not in ('app.notion.com', 'www.notion.so', 'notion.so'):
            raise SyncError('Invalid Notion project page URL.')
        value = url.path.rsplit('/', 1)[-1]
    match = re.search(r'([0-9a-fA-F]{32}|[0-9a-fA-F-]{36})$', value)
    if not match:
        raise SyncError('Invalid Notion page ID.')
    return str(UUID(match[1]))


def rich_text(value, url=None):
    return {'type': 'text', 'text': {'content': value, 'link': {'url': url} if url else None}}


def contents(block):
    return [(part.get('plain_text'), part.get('href')) for part in block['paragraph']['rich_text']]


def notion(sha, content, dry):
    page = page_id()
    info = notion_request('pages/' + page)
    if 'public_url' not in info or info['public_url']:
        raise SyncError('Notion page privacy could not be confirmed.')
    blocks = []
    cursor = None
    while True:
        suffix = '?' + urlencode({'start_cursor': cursor}) if cursor else ''
        result = notion_request(f'blocks/{page}/children{suffix}')
        blocks.extend(block for block in result['results'] if block['type'] == 'paragraph'
                      and not block.get('has_children') and contents(block)
                      and contents(block)[0][0] == MANAGED)
        if not result['has_more']:
            break
        cursor = result['next_cursor']
    if len(blocks) > 1:
        raise SyncError('Multiple Notion managed blocks found.')
    parts = [rich_text(MANAGED), rich_text('\n' + content + '\n')]
    for index, (label, url) in enumerate(links(sha).items()):
        parts.append(rich_text((' · ' if index else '') + label, url))
    expected = [(part['text']['content'], (part['text']['link'] or {}).get('url')) for part in parts]
    existing = blocks[0] if blocks else None
    if existing and contents(existing) == expected:
        return 'unchanged'
    if dry:
        return 'would update'
    paragraph = {'rich_text': parts}
    if existing:
        block_id = existing['id']
        if contents(notion_request('blocks/' + block_id)) != contents(existing):
            raise SyncError('Notion managed block changed during synchronization.')
        notion_request('blocks/' + block_id, 'PATCH', {'paragraph': paragraph})
    else:
        appended = notion_request(f'blocks/{page}/children', 'PATCH',
                                  {'children': [{'object': 'block', 'type': 'paragraph', 'paragraph': paragraph}]})
        block_id = appended['results'][0]['id']
    if contents(notion_request('blocks/' + block_id)) != expected:
        raise SyncError('Notion sync readback did not match.')
    return 'updated'


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    for mode in ('dry-run', 'obsidian', 'notion', 'all'):
        group.add_argument('--' + mode, dest='mode', action='store_const', const=mode)
    args = parser.parse_args()
    mode = args.mode or 'dry-run'
    sha, updated, statuses = read_status()
    content = managed_text(sha, updated, statuses)
    sources = links(sha)
    print('GitHub main: ' + sha)
    targets = []
    if mode in ('dry-run', 'obsidian', 'all'):
        targets.append(('Obsidian', lambda: obsidian(content + '\n'
                        + ' · '.join(f'[{name}]({url})' for name, url in sources.items()), mode == 'dry-run')))
    if mode in ('dry-run', 'notion', 'all'):
        targets.append(('Notion', lambda: notion(sha, content, mode == 'dry-run')))
    failed = False
    for label, operation in targets:
        try:
            print(label + ': ' + operation())
        except (OSError, SyncError, ValueError, KeyError) as exc:
            failed = True
            print(label + ': pending (' + (str(exc) if isinstance(exc, SyncError) else type(exc).__name__) + ')')
    return int(failed)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (SyncError, subprocess.SubprocessError, OSError) as exc:
        raise SystemExit(str(exc) if isinstance(exc, SyncError) else 'Main status could not be read.') from None
