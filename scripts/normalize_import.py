"""Map a local student extract to Sarhad's canonical student CSV."""

import argparse
import csv
import json
import os
import re
import sys
import tempfile
import unicodedata
from datetime import date, datetime
from pathlib import Path


FIELDS = ('internal_code', 'full_name', 'phone', 'parent_contact_name', 'parent_contact',
          'notes', 'status', 'debt_uzs', 'credit_uzs')
APOSTROPHES = str.maketrans(dict.fromkeys('‘’ʻʼ`', "'"))
STATUSES = {'active', 'paused', 'left', 'archived'}


class RowError(ValueError):
    pass


def text(value):
    return ' '.join(unicodedata.normalize('NFC', value).translate(APOSTROPHES).split())


def phone(value):
    if not value:
        return ''
    clean = re.sub(r'[\s()-]', '', value)
    if re.fullmatch(r'[0-9]{9}', clean):
        return '+998' + clean
    if clean.startswith('00'):
        clean = '+' + clean[2:]
    elif re.fullmatch(r'998[0-9]{9}', clean):
        clean = '+' + clean
    if not re.fullmatch(r'\+[1-9][0-9]{8,14}', clean):
        raise RowError('telefon formati noto‘g‘ri')
    return clean


def cutoff(value):
    try:
        if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
            return date.fromisoformat(value).isoformat()
        if re.fullmatch(r'[0-9]{2}\.[0-9]{2}\.[0-9]{4}', value):
            return datetime.strptime(value, '%d.%m.%Y').date().isoformat()
    except ValueError:
        pass
    raise RowError('kesish sanasi yaroqsiz')


def normalize(source, mapping, output):
    columns = mapping['columns']
    date_column = mapping.get('source_date_column')
    fields = set(columns.values()) | ({date_column} if date_column else set())
    if (set(columns) != set(FIELDS) or any(not isinstance(value, str) or not value for value in fields)
            or len(fields) != len(FIELDS) + bool(date_column)):
        raise ValueError('mapping ustunlari yaroqsiz')
    delimiter = mapping.get('delimiter', ',')
    if delimiter not in (',', ';', '\t'):
        raise ValueError('ajratgich yaroqsiz')
    reader = csv.DictReader(source, delimiter=delimiter, strict=True)
    names = reader.fieldnames or []
    if len(names) != len(set(names)) or not fields.issubset(names):
        raise ValueError('manba sarlavhalari mappingga mos emas')
    writer = csv.DictWriter(output, fieldnames=FIELDS)
    writer.writeheader()
    errors = []
    seen = set()
    dates = set()
    for record in reader:
        line = reader.line_num
        try:
            if None in record or any(record[field] is None for field in fields):
                raise RowError('ustunlar yetishmaydi')
            row = {field: text(record[column]) for field, column in columns.items()}
            row['internal_code'] = row['internal_code'].upper()
            if not all(row[field] for field in ('internal_code', 'full_name', 'parent_contact_name', 'parent_contact')):
                raise RowError('majburiy maydon bo‘sh')
            if row['internal_code'] in seen:
                raise RowError('ichki kod takrorlangan')
            if len(row['internal_code']) > 32 or any(len(row[field]) > 180 for field in ('full_name', 'parent_contact_name')):
                raise RowError('maydon uzunligi me’yordan oshgan')
            for field in ('phone', 'parent_contact'):
                row[field] = phone(row[field])
            row['status'] = row['status'].lower()
            if row['status'] not in STATUSES:
                raise RowError('holat qiymati yaroqsiz')
            if any(not re.fullmatch(r'[0-9]{1,13}', row[field]) or int(row[field]) > 10**12
                   for field in ('debt_uzs', 'credit_uzs')):
                raise RowError('qoldiq nol yoki musbat butun UZS bo‘lsin')
            if date_column:
                dates.add(cutoff(text(record[date_column])))
            seen.add(row['internal_code'])
            writer.writerow(row)
        except RowError as exc:
            errors.append({'row': line, 'reason': str(exc)})
    if date_column and len(dates) > 1:
        errors.append({'row': None, 'reason': 'manbada bir nechta kesish sanasi bor'})
    if not seen:
        errors.append({'row': None, 'reason': 'yaroqli qator topilmadi'})
    return {'valid_rows': len(seen), 'errors': errors}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('--mapping', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        mapping = json.loads(args.mapping.read_text(encoding='utf-8-sig'))
        encoding = mapping.get('encoding', 'utf-8-sig')
        if encoding not in ('utf-8-sig', 'cp1251'):
            raise ValueError
        if args.output.exists() or args.source.resolve() == args.output.resolve():
            raise ValueError
        with args.source.open(encoding=encoding, newline='') as source:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='',
                                             dir=args.output.parent, delete=False) as output:
                temporary = Path(output.name)
                try:
                    result = normalize(source, mapping, output)
                except BaseException:
                    output.close()
                    temporary.unlink()
                    raise
        try:
            if not result['errors']:
                os.link(temporary, args.output)
        finally:
            temporary.unlink()
        print(json.dumps(result, ensure_ascii=False))
        return bool(result['errors'])
    except (OSError, ValueError, KeyError, TypeError, csv.Error, AttributeError):
        print('Mapping, manba formati yoki chiqish yo‘lini tekshiring.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
