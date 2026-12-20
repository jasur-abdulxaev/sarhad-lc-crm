from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import sync_notes


class NotesSyncTests(TestCase):
    def test_obsidian_replace_preserves_author_text_and_is_idempotent(self):
        with TemporaryDirectory() as root:
            path = Path(root, 'project.md')
            author = b'# Author\r\n\r\nKeep this\r\n'
            path.write_bytes(author)
            with patch.dict('os.environ', {'OBSIDIAN_VAULT_PATH': root, 'OBSIDIAN_PROJECT_NOTE': 'project.md'}):
                self.assertEqual(sync_notes.obsidian('first', True), 'would update')
                self.assertEqual(path.read_bytes(), author)
                self.assertEqual(sync_notes.obsidian('first', False), 'updated')
                self.assertEqual(sync_notes.obsidian('updated', False), 'updated')
                self.assertEqual(sync_notes.obsidian('updated', False), 'unchanged')
                self.assertTrue(path.read_bytes().startswith(author))
                self.assertEqual(path.read_bytes().count(sync_notes.BEGIN.encode()), 1)

    def test_notion_private_only_and_idempotent(self):
        sha = 'a' * 40
        existing = {}

        def mock_api(path, method='GET', payload=None):
            if path.startswith('pages/'):
                return {'public_url': None}
            if path.endswith('/children') and method == 'PATCH':
                row = payload['children'][0]
                row['id'] = 'managed-id'
                row['paragraph']['rich_text'] = [
                    {'plain_text': part['text']['content'], 'href': (part['text']['link'] or {}).get('url')}
                    for part in row['paragraph']['rich_text']]
                existing.update(row)
                return {'results': [row]}
            if path.endswith('/children'):
                return {'results': ([existing] if existing else []), 'has_more': False}
            return existing

        with (patch.dict('os.environ', {'NOTION_PROJECT_PAGE': 'a' * 32}),
              patch.object(sync_notes, 'notion_request', side_effect=mock_api) as api):
            self.assertEqual(sync_notes.notion(sha, 'status', True), 'would update')
            self.assertEqual(sync_notes.notion(sha, 'status', False), 'updated')
            api.reset_mock()
            self.assertEqual(sync_notes.notion(sha, 'status', False), 'unchanged')
            self.assertTrue(all(len(call.args) == 1 for call in api.call_args_list))
        with (patch.dict('os.environ', {'NOTION_PROJECT_PAGE': 'a' * 32}),
              patch.object(sync_notes, 'notion_request', return_value={'public_url': 'https://public.example'})):
            with self.assertRaises(sync_notes.SyncError):
                sync_notes.notion(sha, 'status', False)
