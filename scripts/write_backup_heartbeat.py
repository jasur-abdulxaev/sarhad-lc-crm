"""Publish the last successful systemd backup time to Node Exporter."""

import os
import tempfile
import time
from pathlib import Path


def main():
    directory = Path(os.environ['STATE_DIRECTORY'])
    with tempfile.TemporaryDirectory(dir=directory, prefix='.heartbeat-') as scratch:
        metric = Path(scratch) / 'sarhad-backup.prom'
        metric.write_text(
            '# TYPE sarhad_backup_last_success_timestamp_seconds gauge\n'
            f'sarhad_backup_last_success_timestamp_seconds {int(time.time())}\n',
            encoding='ascii',
        )
        metric.chmod(0o644)
        metric.replace(directory / metric.name)


if __name__ == '__main__':
    main()
