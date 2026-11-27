"""A compact, local MapReduce-style engine for constituency-level election summaries.

The code explicitly performs MAP -> SHUFFLE/SORT -> REDUCE. It uses local threads
for mapper partitions; it is an educational single-machine demonstration, not a
claim of a deployed Hadoop cluster or production distributed processing system.
"""
from __future__ import annotations
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from time import perf_counter
from typing import Iterable
import pandas as pd

REQUIRED = ["Constituency", "Winner", "Winner_Party", "Winner_Votes", "Margin_Votes"]

def margin_band(margin: int) -> str:
    if margin < 50_000: return "Close (<50k)"
    if margin < 100_000: return "Competitive (50k-99k)"
    if margin < 200_000: return "Clear (100k-199k)"
    return "Wide (200k+)"

def validate_data(frame: pd.DataFrame) -> list[str]:
    errors=[]
    missing=[c for c in REQUIRED if c not in frame.columns]
    if missing: return ["Missing required columns: " + ", ".join(missing)]
    if frame.empty: errors.append("Dataset is empty")
    if frame[REQUIRED].isnull().any().any(): errors.append("Required fields contain missing values")
    if frame["Constituency"].duplicated().any(): errors.append("Duplicate constituency names found")
    try:
        if (pd.to_numeric(frame["Winner_Votes"],errors="raise") < 0).any(): errors.append("Negative winner vote count")
        if (pd.to_numeric(frame["Margin_Votes"],errors="raise") < 0).any(): errors.append("Negative winning margin")
        if (pd.to_numeric(frame["Margin_Votes"],errors="raise") > pd.to_numeric(frame["Winner_Votes"],errors="raise")).any(): errors.append("Margin cannot exceed winner votes")
    except Exception:
        errors.append("Vote and margin columns must contain numeric values")
    return errors

def _mapper_chunk(records: list[dict]) -> list[tuple[str, dict]]:
    emitted=[]
    for row in records:
        party=str(row["Winner_Party"]).strip()
        votes=int(row["Winner_Votes"])
        margin=int(row["Margin_Votes"])
        emitted.append((f"party::{party}", {"seats":1,"winner_votes":votes,"margin_sum":margin,"max_margin":margin}))
        emitted.append((f"margin_band::{margin_band(margin)}", {"count":1}))
        emitted.append((f"constituency::{row['Constituency']}", {"winner":row["Winner"],"party":party,"votes":votes,"margin":margin}))
    return emitted

@dataclass
class MapReduceResult:
    party_summary: pd.DataFrame
    margin_summary: pd.DataFrame
    constituency_summary: pd.DataFrame
    metrics: dict

def run_mapreduce(frame: pd.DataFrame, workers: int = 4) -> MapReduceResult:
    """Execute a local parallel map stage, then shuffle/sort and reduce."""
    errors=validate_data(frame)
    if errors: raise ValueError("; ".join(errors))
    start=perf_counter()
    records=frame.to_dict(orient="records")
    workers=max(1,min(int(workers),len(records)))
    chunk_size=max(1,(len(records)+workers-1)//workers)
    chunks=[records[i:i+chunk_size] for i in range(0,len(records),chunk_size)]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        mapped=list(pool.map(_mapper_chunk,chunks))
    emissions=[item for batch in mapped for item in batch]
    # Shuffle/sort: group identical keys as Hadoop's shuffle phase does.
    shuffle=defaultdict(list)
    for key,value in emissions: shuffle[key].append(value)
    sorted_items=sorted(shuffle.items(), key=lambda x:x[0])
    party_rows=[]; margin_rows=[]; constituency_rows=[]
    for key,values in sorted_items:
        kind,name=key.split("::",1)
        if kind=="party":
            seats=sum(v["seats"] for v in values)
            votes=sum(v["winner_votes"] for v in values)
            margins=[v["margin_sum"] for v in values]
            party_rows.append({"Party":name,"Seats_Won":seats,"Winner_Votes_Summed":votes,
                               "Average_Winning_Margin":round(sum(margins)/seats,2),
                               "Maximum_Winning_Margin":max(margins)})
        elif kind=="margin_band":
            margin_rows.append({"Margin_Band":name,"Constituencies":sum(v["count"] for v in values)})
        elif kind=="constituency":
            v=values[0]
            constituency_rows.append({"Constituency":name,"Winner":v["winner"],"Party":v["party"],
                                      "Winner_Votes":v["votes"],"Winning_Margin":v["margin"]})
    party_df=pd.DataFrame(party_rows).sort_values("Seats_Won",ascending=False).reset_index(drop=True)
    margin_order=["Close (<50k)","Competitive (50k-99k)","Clear (100k-199k)","Wide (200k+)"]
    margin_df=pd.DataFrame(margin_rows)
    margin_df["_order"]=margin_df["Margin_Band"].map({v:i for i,v in enumerate(margin_order)})
    margin_df=margin_df.sort_values("_order").drop(columns="_order").reset_index(drop=True)
    constituency_df=pd.DataFrame(constituency_rows).sort_values("Winning_Margin",ascending=False).reset_index(drop=True)
    elapsed=(perf_counter()-start)*1000
    metrics={"input_records":len(records),"mapper_tasks":len(chunks),"logical_workers":workers,
             "mapper_emissions":len(emissions),"shuffle_keys":len(shuffle),
             "processing_time_ms":round(elapsed,4),"throughput_records_per_second":round(len(records)/(elapsed/1000),2) if elapsed>0 else None,
             "processing_mode":"local threaded MapReduce demonstration"}
    return MapReduceResult(party_df,margin_df,constituency_df,metrics)

if __name__ == "__main__":
    from pathlib import Path
    source=Path(__file__).parent/"data"/"karnataka_lok_sabha_2024.csv"
    data=pd.read_csv(source)
    result=run_mapreduce(data)
    print("\nELECTIONS DATA ANALYTICS - MAPREDUCE RUN")
    print("="*48)
    print("Records:",result.metrics["input_records"])
    print("Mapper tasks:",result.metrics["mapper_tasks"])
    print("Mapper emissions:",result.metrics["mapper_emissions"])
    print("Shuffle keys:",result.metrics["shuffle_keys"])
    print("Processing time (ms):",result.metrics["processing_time_ms"])
    print("\nParty-wise reduction:")
    print(result.party_summary.to_string(index=False))
    output=Path(__file__).parent/"outputs"; output.mkdir(exist_ok=True)
    result.party_summary.to_csv(output/"party_summary.csv",index=False)
    result.margin_summary.to_csv(output/"margin_band_summary.csv",index=False)
    result.constituency_summary.to_csv(output/"constituency_summary.csv",index=False)
    (output/"run_metrics.json").write_text(__import__('json').dumps(result.metrics,indent=2),encoding="utf-8")
