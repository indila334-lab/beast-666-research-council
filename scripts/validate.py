#!/usr/bin/env python3
"""Validate research claims using only Python standard library (no network)."""
from pathlib import Path
import json
from datetime import date

ROOT=Path(__file__).resolve().parents[1]
VALID_KINDS={'text','verified','interpretation','hypothesis','unverified'}
VALID_STATUS={'supported','refuted','open'}

def check_claims(path=ROOT/'research/claims.json'):
    rows=json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(rows,list): raise ValueError('claims must be a list')
    ids=set()
    for c in rows:
        needed={'id','claim','kind','status','as_of','sources','counterevidence_or_limits'}
        if not isinstance(c,dict) or not needed<=c.keys():raise ValueError('missing claim fields')
        if not c['id'] or c['id'] in ids: raise ValueError('duplicate/empty claim id')
        ids.add(c['id'])
        if c['kind'] not in VALID_KINDS or c['status'] not in VALID_STATUS:raise ValueError('invalid label')
        date.fromisoformat(c['as_of'])
        if not isinstance(c['sources'],list):raise ValueError('sources must be list')
        if c['status']=='supported' and not c['sources']:raise ValueError('supported claim lacks source')
        if not isinstance(c['counterevidence_or_limits'],str) or not c['counterevidence_or_limits'].strip():raise ValueError('missing counterargument')
    return len(rows)

if __name__=='__main__':
    print(f'CLAIMS_VALIDATED={check_claims()}')
