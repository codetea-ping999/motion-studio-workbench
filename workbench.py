"""Offline catalog and planning/receipt checks; never invokes upstream code."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys
from datetime import datetime

ROOT = Path(__file__).resolve().parent
LOCK = ROOT / 'sources.lock.json'
ROLES = {'hypit':'orchestration','ltx2':'generation','ltx-desktop':'generation','open-sora':'generation','opencut':'editing','editly':'editing'}
PROFILES = ('edit-existing','desktop-generation','research-generation','original-agent-planning')
ENGINES = ('ltx2','open-sora')
EDITORS = ('editly','opencut')
SHA = re.compile(r'[0-9a-f]{40}\Z')
REPO = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z')
GATES = {
 'rights':'Original or authorized assets, consent, model and service terms',
 'scope':'Pinned versions, expected output and approved resource budget',
 'preflight':'Actual hardware, free memory/disk, exact weights and network boundary',
 'generation':'Actual short run, settings, log and resource measurement',
 'review':'Real frame, movement, identity, temporal and audio-sync review',
 'edit':'Actual timeline operations; original inputs unchanged',
 'export':'Decode and check codec, frame count, duration, audio/silence',
 'final-human':'Human observation and explicit decision; publishing separately approved',
}
class Invalid(ValueError): pass

def need(ok, message):
    if not ok: raise Invalid(message)

def nonempty(v):
    return isinstance(v,str) and bool(v.strip()) and not any(ord(c)<32 for c in v)

def safe_doc(v):
    return nonempty(v) and all(re.fullmatch(r'[A-Za-z0-9_.-]+',p) and p not in ('.','..') for p in v.split('/'))

def validate(data):
    need(isinstance(data,dict) and type(data.get('schema')) is int and data['schema']==1,'invalid schema')
    stamp=data.get('verified_at_utc'); need(nonempty(stamp) and datetime.fromisoformat(stamp).utcoffset() is not None,'timestamp missing timezone')
    rows=data.get('items'); need(isinstance(rows,list) and len(rows)==len(ROLES),'expected six records')
    ids=set(); repos=set()
    for r in rows:
        need(isinstance(r,dict),'invalid row')
        for k in ('id','role','repo','url','license','branch','commit','readme','purpose_en','purpose_ja','requirements_en','requirements_ja','caution_en','caution_ja','risk','verification'):
            need(nonempty(r.get(k)),f'invalid {k}')
        need(r['id'] in ROLES and r['id'] not in ids and ROLES[r['id']]==r['role'],'invalid or duplicate source role/id')
        need(REPO.fullmatch(r['repo']) and all(c not in ('.','..') for c in r['repo'].split('/')) and r['repo'].lower() not in repos,'duplicate or invalid repo')
        need(r['url']=='https://github.com/'+r['repo'],'invalid source URL')
        need(SHA.fullmatch(r['commit']) and safe_doc(r['readme']),'invalid README reference')
        need(type(r.get('archived')) is bool and r['risk'] in ('medium','high') and r['verification']=='metadata-readme-only','invalid state')
        rel=r.get('latest_release_api')
        if rel is not None:
            need(isinstance(rel,dict),'invalid release')
            need(nonempty(rel.get('tag')) and re.fullmatch(r'[A-Za-z0-9_.-]+',rel['tag']) and nonempty(rel.get('commit')) and SHA.fullmatch(rel['commit']) and safe_doc(rel.get('readme')),'invalid release fields')
            need(rel.get('url')==r['url']+'/releases/tag/'+rel['tag'],'invalid release URL')
        ids.add(r['id']); repos.add(r['repo'].lower())
    refs=data.get('additional_evidence'); need(isinstance(refs,list) and len(refs)==5,'expected model/license references')
    seen=set()
    for ref in refs:
        need(isinstance(ref,dict) and nonempty(ref.get('id')) and ref['id'] not in seen,'invalid evidence id')
        need(nonempty(ref.get('url')) and re.fullmatch(r'https://(?:github\.com|huggingface\.co)/[A-Za-z0-9_.\-/]+',ref['url']),'invalid evidence URL'); seen.add(ref['id'])
    return data

def load(): return validate(json.loads(LOCK.read_text(encoding='utf-8')))

def plan(data,profile,engine=None,editor='editly'):
    need(profile in PROFILES and editor in EDITORS,'invalid profile/editor')
    if profile=='research-generation': need(engine in ENGINES,'research profile requires one explicit engine')
    else: need(engine is None,'engine only allowed for research profile')
    items={'edit-existing':[], 'desktop-generation':['ltx-desktop'], 'research-generation':[engine], 'original-agent-planning':['hypit']}[profile]+[editor]
    sources={r['id']:r for r in data['items']}
    stages=['rights','scope']
    if profile in ('desktop-generation','research-generation'): stages+=['preflight','generation']
    stages+=['review','edit','export','final-human']
    components=[]
    for i in items:
        r=sources[i]
        components.append({'id':i,'repo':r['repo'],'reference':r['url']+'/blob/'+r['commit']+'/'+r['readme'],'risk':r['risk'],'requirements':r['requirements_en'],'caution':r['caution_en'],'status':'not-executed'})
    return {'profile':profile,'engine':engine,'editor':editor,'mode':'planning-only','components':components,'gates':[{'id':s,'requirement':GATES[s]} for s in stages],'external_services':'not-approved','publication':'not-approved'}

def template(p):
    return {'schema':1,'profile':p['profile'],'engine':p['engine'],'editor':p['editor'],'gates':[{'id':g['id'],'status':'pending','observation':'','evidence_reference':''} for g in p['gates']]}

def check(data,receipt):
    need(isinstance(receipt,dict) and type(receipt.get('schema')) is int and receipt['schema']==1,'invalid receipt')
    p=plan(data,receipt.get('profile'),receipt.get('engine'),receipt.get('editor'))
    rows=receipt.get('gates'); need(isinstance(rows,list) and len(rows)==len(p['gates']),'missing or extra gate records')
    ids={g['id'] for g in p['gates']}; seen=set(); blocked=[]
    for row in rows:
        need(isinstance(row,dict),'invalid gate'); i=row.get('id'); need(isinstance(i,str) and i in ids and i not in seen,'unknown or duplicate gate'); seen.add(i)
        status=row.get('status'); need(status in ('pass','fail','pending'),'invalid status')
        need(isinstance(row.get('observation'),str) and isinstance(row.get('evidence_reference'),str),'invalid evidence fields')
        if status=='pass': need(nonempty(row['observation']) and nonempty(row['evidence_reference']),'pass requires observation and evidence reference')
        else: blocked.append(i)
    return {'status':'receipt-fields-complete' if not blocked else 'blocked','blocked_gates':blocked,'notice':'Only receipt structure checked. Claims, evidence files, rights, media quality, runtime and publication are not verified.'}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('validate'); sub.add_parser('sources')
    for c in ('plan','template'):
        q=sub.add_parser(c); q.add_argument('--profile',choices=PROFILES,required=True); q.add_argument('--engine',choices=ENGINES); q.add_argument('--editor',choices=EDITORS,default='editly')
    q=sub.add_parser('check'); q.add_argument('receipt',type=Path)
    a=parser.parse_args(argv)
    try:
        d=load()
        if a.cmd=='validate': print('PASS: six pinned records; metadata validation only.'); return 0
        if a.cmd=='sources': r=d
        elif a.cmd=='check': r=check(d,json.loads(a.receipt.read_text(encoding='utf-8')))
        else:
            p=plan(d,a.profile,a.engine,a.editor); r=p if a.cmd=='plan' else template(p)
        print(json.dumps(r,ensure_ascii=False,indent=2)); return 1 if a.cmd=='check' and r['blocked_gates'] else 0
    except (OSError,ValueError,TypeError,KeyError) as e:
        print(f'Error: {e}',file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())
