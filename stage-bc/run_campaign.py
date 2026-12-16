"""Run the Stage B/C verification campaign with verifyta (one query per call).

Usage (from experiments/stagebc):
  python run_campaign.py --verifyta "C:\\Program Files (x86)\\UPPAAL-5.0.0\\bin\\verifyta.exe" --smoke
  python run_campaign.py --verifyta "...verifyta.exe" --stage B
  python run_campaign.py --verifyta "...verifyta.exe" --stage NC
  python run_campaign.py --verifyta "...verifyta.exe" --stage C

Each run writes results/<stage>_<UTC stamp>/ with raw logs per query,
results.csv (config, requirement, verdict, value, seconds, model sha256) and
environment.json. Raw logs are kept for every query.
"""
import argparse, csv, hashlib, json, platform, re, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMOKE = ['S0_P', 'S1_P']


def load_queries(qfile):
    out, qid = [], None
    for line in Path(qfile).read_text(encoding='utf-8').splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith('//'):
            qid = s[2:].strip()
        else:
            out.append((qid or f'Q{len(out) + 1}', s))
            qid = None
    return out


def classify(text, code):
    low = text.lower()
    if code != 0 or 'error' in low or 'syntax' in low:
        return 'ERROR'
    if re.search(r'formula is not satisfied', low):
        return 'NOT_SATISFIED'
    if re.search(r'formula is maybe satisfied', low):
        return 'MAYBE'
    if re.search(r'formula is satisfied', low):
        return 'SATISFIED'
    return 'UNPARSED'


def sup_value(text):
    # verifyta prints e.g. "recoveryObserver.xr <= 54" or "final_battery <= 16" for sup queries
    if '???' in text:
        return 'n/a'  # predicate unreachable: supremum undefined
    m = re.findall(r'(?:<=|≤|=)\s*(-?\d+|inf|∞)', text)
    return m[-1] if m else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verifyta', required=True)
    ap.add_argument('--stage', choices=['B', 'NC', 'C', 'ALL'], default='ALL')
    ap.add_argument('--smoke', action='store_true', help='S0_P and S1_P only, short timeout')
    ap.add_argument('--only', nargs='*', help='restrict to these config ids')
    ap.add_argument('--timeout', type=int, default=300)
    ap.add_argument('--search', default='', help='extra engine option, e.g. -o1 (DFS)')
    a = ap.parse_args()

    rows = list(csv.DictReader((HERE / 'generated' / 'manifest.csv').open(encoding='utf-8')))
    if a.smoke:
        rows = [r for r in rows if r['config_id'] in SMOKE]
        a.timeout = min(a.timeout, 120)
    elif a.only:
        rows = [r for r in rows if r['config_id'] in a.only]
    elif a.stage != 'ALL':
        rows = [r for r in rows if r['stage'] == a.stage]

    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    tag = 'SMOKE' if a.smoke else a.stage
    out = HERE / 'results' / f'{tag}_{stamp}'
    (out / 'logs').mkdir(parents=True, exist_ok=True)
    ver = subprocess.run([a.verifyta, '-v'], capture_output=True, text=True)
    (out / 'environment.json').write_text(json.dumps({
        'verifyta': a.verifyta, 'verifyta_version': (ver.stdout + ver.stderr).strip(),
        'python': sys.version, 'platform': platform.platform(), 'timeout_s': a.timeout,
        'search_option': a.search, 'stage': tag, 'started_utc': stamp}, indent=2), encoding='utf-8')

    fields = ['config_id', 'stage', 'scenario', 'policy', 'N', 'DELAY_MAX', 'RECOVERY_DEADLINE',
              'requirement', 'formula', 'verdict', 'value', 'seconds', 'exit_code', 'model_sha256']
    res = (out / 'results.csv').open('w', newline='', encoding='utf-8')
    w = csv.DictWriter(res, fieldnames=fields); w.writeheader()
    counts = {}
    for r in rows:
        model = HERE / r['model']
        sha = hashlib.sha256(model.read_bytes()).hexdigest()
        for qid, formula in load_queries(HERE / r['queries']):
            qf = out / 'logs' / f"{r['config_id']}__{qid}.q"
            qf.write_text(formula + '\n', encoding='utf-8')
            cmd = [a.verifyta] + ([a.search] if a.search else []) + [str(model), str(qf)]
            t0 = time.perf_counter()
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout)
                text, code = p.stdout + '\n' + p.stderr, p.returncode
                verdict = classify(text, code)
            except subprocess.TimeoutExpired:
                text, code, verdict = 'TIMEOUT', -1, 'TIMEOUT'
            dt = time.perf_counter() - t0
            (out / 'logs' / f"{r['config_id']}__{qid}.log").write_text(text, encoding='utf-8')
            value = sup_value(text) if formula.startswith('sup') and verdict != 'ERROR' else ''
            w.writerow({**{k: r[k] for k in ('config_id', 'stage', 'scenario', 'policy', 'N', 'DELAY_MAX',
                                              'RECOVERY_DEADLINE')},
                        'requirement': qid, 'formula': formula, 'verdict': verdict, 'value': value,
                        'seconds': f'{dt:.2f}', 'exit_code': code, 'model_sha256': sha})
            res.flush()
            counts[verdict] = counts.get(verdict, 0) + 1
            print(f"{r['config_id']:<22} {qid:<5} {verdict:<14} {value:>5} {dt:7.2f}s")
            if verdict == 'ERROR' and a.smoke:
                print('--- verifyta output ---\n' + text[-1500:])
    res.close()
    print('Summary:', counts)
    print('Evidence:', out)


if __name__ == '__main__':
    main()
