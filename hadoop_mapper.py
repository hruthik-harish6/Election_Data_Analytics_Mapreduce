#!/usr/bin/env python3
import sys,csv,json
reader=csv.DictReader(sys.stdin)
for row in reader:
    try:
        party=row['Winner_Party'].strip(); votes=int(row['Winner_Votes']); margin=int(row['Margin_Votes'])
    except Exception:
        continue
    print(f"party:{party}\t"+json.dumps({'seats':1,'winner_votes':votes,'margin_sum':margin}))
    band='Close (<50k)' if margin<50000 else 'Competitive (50k-99k)' if margin<100000 else 'Clear (100k-199k)' if margin<200000 else 'Wide (200k+)'
    print(f"margin:{band}\t"+json.dumps({'count':1}))
