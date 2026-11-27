import pandas as pd
from pathlib import Path
from mapreduce_engine import run_mapreduce, validate_data

def test_dataset_and_reducer():
    p=Path(__file__).parent/'data'/'karnataka_lok_sabha_2024.csv'
    df=pd.read_csv(p)
    assert len(df)==28
    assert validate_data(df)==[]
    out=run_mapreduce(df,workers=4)
    seats=out.party_summary.set_index('Party')['Seats_Won'].to_dict()
    assert seats=={'BJP':17,'INC':9,'JD(S)':2}
    assert int(out.margin_summary['Constituencies'].sum())==28

if __name__=='__main__':
    test_dataset_and_reducer(); print('PASS: dataset validation and MapReduce aggregation')
