"""Replay archived analyses in a disposable tree with the current Python interpreter."""
import argparse
import ast
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = {
    'run1': 'gate_null flaws behaviour learning contributions'.split(),
    'run2': ('failure funnel agreement judge_audit candidates counterfactual cf_validate '
             'pool_ceiling gatetable p_rewrites p_memory h1 h1_effort stats_audit').split(),
}
REPORT_FILES = {
    'run1': 'SUMMARY.md attempts.csv safety.json'.split(),
    'run2': 'SUMMARY.md attempts.csv contributions.csv dashboard.html episodes.csv evaluations.csv'.split(),
}
ORDERED_DISPLAYS = {'run2_candidates.txt', 'run2_agreement.txt'}
DISPLAY_DICT = re.compile(r'\{[^{}\n]*\}')


def copy_inputs(work):
    archives = ['Stage 4/datasets', 'Stage 4/prompts', 'Stage 4/manifests', 'Stage 5/meeseeks', 'Stage 5/config']
    for name in archives:
        shutil.copytree(ROOT.parent / 'archive' / name, work.parent / 'archive' / name,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.pytest_cache'))
    folders = ['independent_analysis/scripts']
    for run in SCRIPTS:
        folders.extend(f'meeseeks_{run}/{name}' for name in (run, 'config', 'data', 'hidden', 'prompts'))
        live = work / f'meeseeks_{run}/live'
        live.mkdir(parents=True)
        for name in ('run.sqlite', 'ledger.sqlite', 'attempts.csv'):
            shutil.copyfile(ROOT / f'meeseeks_{run}/live' / name, live / name)
    for name in folders:
        shutil.copytree(ROOT / name, work / name,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.pytest_cache'))


def compare(expected, actual):
    before, after = expected.read_bytes(), actual.read_bytes()
    if before == after:
        return 'identical'
    # Text written on Windows may use CRLF. Ignore this formatting difference only.
    left, right = (part.decode('utf-8').replace('\r\n', '\n') for part in (before, after))
    if left == right:
        return 'newline style'
    if expected.name in ORDERED_DISPLAYS:
        # These two tabulations iterate over sets. Preserve every line, key and value,
        # and canonicalise only the order of entries in their printed dictionaries.
        def ordered_dictionary(match):
            items = ast.literal_eval(match.group(0))
            if not isinstance(items, dict):
                return match.group(0)
            return repr(sorted(items.items(), key=lambda pair: repr(pair[0])))
        if DISPLAY_DICT.sub(ordered_dictionary, left) == DISPLAY_DICT.sub(ordered_dictionary, right):
            return 'printed dictionary order'
    raise ValueError(f'Archived and generated values differ for {expected.relative_to(ROOT)}')


def replay(work, products, reports):
    copy_inputs(work)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    env.pop('MEESEEKS_LIVE', None)
    env.pop('OPENAI_API_KEY', None)
    results = []
    analysis_out = products / 'independent_analysis'
    analysis_out.mkdir(parents=True)
    for run, names in SCRIPTS.items():
        cwd = work / 'independent_analysis/scripts' / run
        for name in names:
            result = analysis_out / f'{run}_{name}.txt'
            with result.open('wb') as stream:
                subprocess.run([sys.executable, f'{name}.py'], cwd=cwd, env=env, stdout=stream, check=True)
            original = ROOT / 'independent_analysis/outputs' / result.name
            results.append((result.relative_to(products), compare(original, result)))
        if reports:
            run_name = f'meeseeks_{run}'
            original = ROOT / run_name / 'live'
            out = products / run_name
            out.mkdir()
            subprocess.run([sys.executable, '-m', run, 'report', 'live', '--out', str(out)],
                           cwd=work / run_name, env=env, check=True, stdout=subprocess.DEVNULL)
            expected = set(map(Path, REPORT_FILES[run]))
            expected.update(p.relative_to(original) for p in (original / 'versions').glob('*') if p.is_file())
            observed = {p.relative_to(out) for p in out.rglob('*') if p.is_file()}
            if expected != observed:
                raise ValueError(f'{run_name} generated a different file set: {expected ^ observed}')
            for path in sorted(expected):
                results.append((Path(run_name) / path, compare(original / path, out / path)))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reports', action='store_true', help='also regenerate both experiment reports (needs the run dependencies)')
    parser.add_argument('--output', type=Path, help='retain verified products in a new directory')
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error('--output must name a new directory')
    with tempfile.TemporaryDirectory(prefix='meeseeks-replay-') as folder:
        tmp = Path(folder)
        products = tmp / 'products'
        results = replay(tmp / 'experiments', products, args.reports)
        for path, status in results:
            if status != 'identical':
                print(f'{path}: same values ({status})')
        exact = sum(status == 'identical' for _, status in results)
        print(f'{len(results)} files verified; {exact} byte-identical.')
        if args.output:
            shutil.copytree(products, args.output)
            print(f'Verified files saved in {args.output}')


if __name__ == '__main__':
    main()
