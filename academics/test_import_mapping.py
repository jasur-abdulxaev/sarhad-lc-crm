import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import normalize_import


class MappingTests(TestCase):
    def mapping(self):
        return {'encoding': 'utf-8-sig', 'delimiter': ';', 'source_date_column': 'date',
                'columns': {field: field for field in normalize_import.FIELDS}}

    def source(self, *overrides):
        stream = io.StringIO()
        fields = (*reversed(normalize_import.FIELDS), 'date')
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter=';')
        writer.writeheader()
        for index, override in enumerate(overrides):
            row = dict(internal_code=f'syn-{index}', full_name='  O‘g‘il  Исаев  ', phone='(90)001 00 00',
                       parent_contact_name='Sun’iy Vasiy', parent_contact='+998900010000', notes='',
                       status='active', debt_uzs='0', credit_uzs='0', date='25.11.2026')
            writer.writerow(row | override)
        return stream.getvalue()

    def test_encoding_reordered_semicolon_shared_phone_and_date(self):
        for encoding in ('utf-8-sig', 'cp1251'):
            with self.subTest(encoding=encoding), TemporaryDirectory() as directory:
                root = Path(directory)
                source = root / 'synthetic.csv'
                content = self.source({}, {'date': '2026-11-25'})
                source.write_bytes(content.encode(encoding))
                mapping = root / 'mapping.yaml'
                mapping.write_text(json.dumps(self.mapping() | {'encoding': encoding}), encoding='utf-8')
                output = root / 'canonical.csv'
                with patch('sys.argv', ['normalize_import', str(source), '--mapping', str(mapping), '--output', str(output)]):
                    self.assertFalse(normalize_import.main())
                with output.open(encoding='utf-8', newline='') as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(len(rows), 2)
                self.assertEqual(rows[0]['full_name'], "O'g'il Исаев")
                self.assertEqual(rows[0]['phone'], rows[1]['phone'])
                self.assertEqual(rows[0]['phone'], '+998900010000')

    def test_errors_are_row_numbered_and_do_not_contain_source_values(self):
        content = self.source({}, {'internal_code': 'SYN-0'}, {'full_name': ''}, {'date': '31.02.2026'},
                              {'debt_uzs': '-400'}, {'full_name': 'X' * 181})
        result = normalize_import.normalize(io.StringIO(content), self.mapping(), io.StringIO())
        self.assertEqual(result['valid_rows'], 1)
        self.assertEqual([error['row'] for error in result['errors']], [3, 4, 5, 6, 7])
        self.assertNotIn('-400', json.dumps(result))
