#!/usr/bin/env python3
"""Toont een akte van Open Archieven met alle personen en rollen: python3 toon.py CODE:ID [CODE:ID ...]"""
import os, sys, signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zoek

def plat(x):
    if isinstance(x, dict):
        return ' '.join(plat(v) for k, v in x.items() if k not in ('pid', 'eid'))
    if isinstance(x, list):
        return ' | '.join(plat(v) for v in x)
    return str(x)

def lijst(x):
    return x if isinstance(x, list) else [x] if x else []

signal.signal(signal.SIGPIPE, signal.SIG_DFL)
for a in sys.argv[1:]:
    archief, i = a.split(':', 1)
    r = zoek.oa('show', archive=archief, identifier=i)
    d = r[0] if isinstance(r, list) else r
    rol = {plat(e.get('a2a_PersonKeyRef')): plat(e.get('a2a_RelationType'))
           for k in ('a2a_RelationEP', 'a2a_RelationPP') for e in lijst(d.get(k)) if isinstance(e, dict)}
    print(a, '|', plat(d.get('a2a_Event'))[:150])
    for p in lijst(d.get('a2a_Person')):
        print('    ', rol.get(str(p.get('pid')), ''), plat(p.get('a2a_PersonName')),
              plat(p.get('a2a_Age')) if p.get('a2a_Age') else '',
              '*' + plat(p['a2a_BirthDate']) if p.get('a2a_BirthDate') else '')
    bron = d.get('a2a_Source', {}).get('a2a_SourceRemark')
    if bron:
        print('    opm:', plat(bron)[:250])
    if d.get('a2a_Event', {}).get('a2a_EventRemark'):
        print('    gebeurtenis:', plat(d['a2a_Event']['a2a_EventRemark'])[:200])
