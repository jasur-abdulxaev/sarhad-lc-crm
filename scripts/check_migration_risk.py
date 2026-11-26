"""Flag review-sensitive operations in added Django migrations."""

import argparse
import ast
import pathlib
import subprocess
import sys


REVIEW = {'RemoveField', 'DeleteModel', 'RenameField', 'RenameModel', 'AlterField',
          'AddIndex', 'AddConstraint', 'RunSQL', 'RunPython', 'SeparateDatabaseAndState'}


def risks(path):
    for call in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
            continue
        operation = call.func.attr
        if operation in REVIEW:
            yield operation
        if operation == 'AddField':
            field = next((keyword.value for keyword in call.keywords if keyword.arg == 'field'), None)
            if not isinstance(field, ast.Call) or not any(
                    keyword.arg == 'null' and isinstance(keyword.value, ast.Constant) and keyword.value.value is True
                    for keyword in field.keywords):
                yield 'AddField without explicit null=True'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', required=True)
    args = parser.parse_args()
    changes = subprocess.check_output(['git', 'diff', '--name-only', '--no-renames', '--diff-filter=AMD', '-z',
                                       args.base, '--', ':(glob)**/migrations/*.py']).decode().split('\0')
    risk_found = False
    for item in filter(None, changes):
        path = pathlib.Path(item)
        operations = risks(path) if path.is_file() else ['Migration file removed']
        for operation in sorted(set(operations)):
            risk_found = True
            print(f'{path}: {operation}')
    if risk_found:
        print('Review migration lock and compatibility in docs/ops/MIGRATIONS.md.', file=sys.stderr)
        return 1
    print('No review-sensitive new migrations detected.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
