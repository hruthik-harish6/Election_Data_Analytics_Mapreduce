#!/usr/bin/env python3
import sys,json
current=None; seats=votes=margin=count=0

def emit(key,seats,votes,margin,count):
    if key is None: return
    if key.startswith('party:'):
        print(f"{key}\tseats={seats}\twinner_votes={votes}\taverage_margin={margin/seats if seats else 0:.2f}")
    else:
        print(f"{key}\tconstituencies={count}")

for line in sys.stdin:
    try:
        key,raw=line.rstrip('\n').split('\t',1); value=json.loads(raw)
    except Exception: continue
    if current is not None and key!=current:
        emit(current,seats,votes,margin,count); seats=votes=margin=count=0
    current=key
    seats+=int(value.get('seats',0)); votes+=int(value.get('winner_votes',0)); margin+=int(value.get('margin_sum',0)); count+=int(value.get('count',0))
emit(current,seats,votes,margin,count)
