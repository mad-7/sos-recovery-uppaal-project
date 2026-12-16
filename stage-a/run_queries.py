"""Run one symbolic UPPAAL query per process and preserve evidence.

Only invokes a user-supplied verifier. No model edits or network requests.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def classify(text, returncode):
    if returncode != 0:
        return 'ERROR'
    if re.search(r'\b(?:syntax error|type error|out of memory|out-of-memory|license error|invalid expression|verification aborted)\b',text,re.I):
        return 'ERROR'
    verdicts=re.findall(r'Formula is (NOT satisfied|satisfied|MAYBE satisfied)\.',text,re.I)
    if len(verdicts) != 1:
        return 'UNPARSED'
    return {'not satisfied':'NOT_SATISFIED','satisfied':'SATISFIED','maybe satisfied':'INCONCLUSIVE'}[verdicts[0].lower()]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verifyta',required=True,type=Path)
    p.add_argument('--version-label',required=True,help='Exact installed version, copied from the application')
    p.add_argument('--model',type=Path,default=ROOT/'models/baseline-query-ready.xml')
    p.add_argument('--queries',type=Path,default=ROOT/'queries/baseline-smoke.q')
    p.add_argument('--timeout',type=float,default=120)
    p.add_argument('--scenario',default='baseline-uncontrolled')
    p.add_argument('--policy',default='legacy')
    p.add_argument('--enable-extended',action='store_true')
    p.add_argument('--engine-option',action='append',default=[],help='Pass one supported verifyta flag, e.g. --engine-option=-t1')
    args=p.parse_args()
    for path in (args.verifyta,args.model,args.queries):
        if not path.is_file(): p.error('File does not exist: '+str(path))
    if args.timeout <= 0: p.error('timeout must be positive')
    if args.queries.suffix=='.in' and not args.enable_extended:
        p.error('Extended queries require the instrumented model. Read instrumentation-contract.md and pass --enable-extended explicitly.')
    queries=[line.strip() for line in args.queries.read_text(encoding='utf-8-sig').splitlines() if line.strip() and not line.lstrip().startswith('//')]
    if not queries: p.error('No queries found')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    out=ROOT/'results'/('run_'+stamp)
    out.mkdir(parents=True,exist_ok=False)
    model=args.model.resolve()
    query_file=args.queries.resolve()
    meta={'created_utc':stamp,'verifyta':str(args.verifyta.resolve()),'verifyta_sha256':sha(args.verifyta),'version_label':args.version_label,'model':str(model),'model_sha256':sha(model),'query_source':str(query_file),'query_sha256':sha(query_file),'scenario':args.scenario,'policy':args.policy,'engine_options':args.engine_option,'timeout_seconds':args.timeout,'resource_metrics':'Not sampled by this runner; retain verifier statistics where emitted','status':'running'}
    (out/'environment.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    fields=['query_id','formula','verdict','exit_code','elapsed_seconds','model_sha256','scenario','policy','log']
    problem=False
    with (out/'verification.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for n,formula in enumerate(queries,1):
            query_id=f'Q{n:03}'
            qpath=out/(query_id+'.q'); qpath.write_text(formula+'\n',encoding='utf-8')
            command=[str(args.verifyta.resolve()),*args.engine_option,str(model),str(qpath.resolve())]
            start=time.perf_counter(); exit_code=None
            try:
                result=subprocess.run(command,cwd=out,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=args.timeout,shell=False)
                exit_code=result.returncode
                output=result.stdout+'\n--- STDERR ---\n'+result.stderr
                verdict=classify(output,exit_code)
            except subprocess.TimeoutExpired as exc:
                def decoded(v): return v.decode('utf-8','replace') if isinstance(v,bytes) else (v or '')
                output=decoded(exc.stdout)+'\n--- STDERR ---\n'+decoded(exc.stderr)+'\nTIMEOUT\n'
                verdict='TIMEOUT'
            except OSError as exc:
                output=str(exc); verdict='ERROR'
            elapsed=time.perf_counter()-start
            log=out/(query_id+'.log'); log.write_text(output,encoding='utf-8')
            (out/(query_id+'.command.json')).write_text(json.dumps(command,indent=2),encoding='utf-8')
            w.writerow(dict(zip(fields,[query_id,formula,verdict,exit_code,f'{elapsed:.6f}',meta['model_sha256'],args.scenario,args.policy,log.name])))
            f.flush()
            print(query_id,verdict,f'{elapsed:.3f}s',flush=True)
            problem |= verdict in ('ERROR','TIMEOUT','UNPARSED','INCONCLUSIVE')
    meta['status']='completed_with_inconclusive_runs' if problem else 'completed'
    (out/'environment.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print('Evidence:',out)
    return 2 if problem else 0

if __name__=='__main__':
    sys.exit(main())
