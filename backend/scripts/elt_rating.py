import asyncio
import csv
from pathlib import Path

import httpx
from app.database import engine
from app.models import RawMetricRecord
from sqlalchemy import delete, insert

CSV_DIR = Path(__file__).resolve().parent.parent / 'data' 
URL = 'https://docs.google.com/spreadsheets/d/1lIBTPfrnWqKXFGtRRADZOQvK1OPc1kHU6KBLiLMRR1s/gviz/tq?tqx=out:csv'

def fetch_raw_metric_records():
    r = httpx.get(URL, follow_redirects=True)
    r.raise_for_status()
    
    with open(CSV_DIR / 'rating.csv', 'wb') as f:
        f.write(r.content)

    with open(CSV_DIR / 'rating.csv') as f:
        rows = list(csv.reader(f))
        
    return rows

def parse_raw_metric_records(rows):
    metrics = rows.pop(0)
    del metrics[0]

    metric_grade_map = {}

    for i, metric in enumerate(metrics):
        metric = metric.replace('source', '').rstrip()
        metric, _, grade = metric.partition('_')
        metric_grade_map[i] = (metric, grade)
    
    columns = [
        {
            'raw_region_name': row[0],
            'raw_metric_name':metric,
            'raw_grade_name': grade,
            'raw_value': row[i + 1]
        }
        for row in rows
        for i, (metric, grade) in metric_grade_map.items()
    ]

    return columns

async def main():
    async with engine.begin() as conn:

        rows = fetch_raw_metric_records()
        columns = parse_raw_metric_records(rows)

        await conn.execute(delete(RawMetricRecord))
        await conn.execute(insert(RawMetricRecord).values(columns))

if __name__ == '__main__':
    asyncio.run(main())