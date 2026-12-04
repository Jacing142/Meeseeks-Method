"""Run the archived Run 2 scripted checklist sequentially in a disposable workspace."""
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

from replay_archive import copy_inputs


def main():
    os.environ.pop('MEESEEKS_LIVE', None)
    os.environ.pop('OPENAI_API_KEY', None)
    with tempfile.TemporaryDirectory(prefix='meeseeks-scripted-') as folder:
        work = Path(folder) / "experiments"
        copy_inputs(work)
        sys.path.insert(0, str(work / 'meeseeks_run2'))
        from run2 import __main__ as cli, runner

        class SequentialFakeRun(runner.Run2):
            def __init__(self, *args, **kwargs):
                if kwargs.get('live') is not False:
                    raise ValueError('This runner accepts only the scripted experiment.')
                super().__init__(*args, **kwargs, workers=1)

        with patch.object(runner, 'Run2', SequentialFakeRun):
            return cli.main(['dry-run'])


if __name__ == '__main__':
    raise SystemExit(main())
