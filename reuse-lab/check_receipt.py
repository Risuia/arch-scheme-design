"""Requires a clean R2 sample. Supply current.json entry_summary.json adapter_log.json."""
from receipt import read,signature,verify,require
from copy import deepcopy
import sys
base=[read(p) for p in sys.argv[1:4]]
verify(*base);key=signature(*base)
for n in range(7):
    c,s,a=deepcopy(base)
    if n==0:c.update(execution_ms=999,run_steps=['spacing HIT'])
    if n==1:c.update(state='MISSING',missing=['audit'])
    if n==2:c['external_hashes']['audit']='1'*64
    if n==3:c['rows'].pop()
    if n==4:a['gate']['raw_check']['BLD-SEP']['F1-F2']=9.9999
    if n==5:s['release']=True
    if n==6:a['audit']['audit_input_fatal']=['bad']
    require((signature(c,s,a)==key)==(n==0),'id')
    try:verify(c,s,a)
    except ValueError:require(n!=0,'false alarm')
    else:require(n==0,'missed anomaly')
print('PASS 7 mutations')
