import asyncio
import csv
import logging
from pathlib import Path

import httpx
from app.database import engine
from app.models import NormalizedMetricRecord, RawMetricRecord, RegionRating
from sqlalchemy import delete, insert

logger = logging.getLogger(__name__)

CSV_DIR = Path(__file__).resolve().parent.parent / 'data' 
URL = 'https://docs.google.com/spreadsheets/d/1lIBTPfrnWqKXFGtRRADZOQvK1OPc1kHU6KBLiLMRR1s/gviz/tq?tqx=out:csv'

TRANSACTIONAL_MODELS = (RegionRating, NormalizedMetricRecord, RawMetricRecord) 

async def clear_transactional_tables(conn):
     for model in TRANSACTIONAL_MODELS:
         await conn.execute(delete(model))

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
    try:
        async with engine.begin() as conn:

            await clear_transactional_tables(conn)
            logger.info('Существующие записи в транзакционных таблицах очищены')

            rows = fetch_raw_metric_records()
            logger.info('Сырые записи метрик извлечены')

            columns = parse_raw_metric_records(rows)
            logger.info('Сырые записи метрик преобразованы')

            await conn.execute(insert(RawMetricRecord).values(columns))
            logger.info('Таблица raw_metric_records заполнена (%d строк)', len(columns))
    except ConnectionRefusedError:
        logger.error('Не удалось установить соединение с PostgreSQL')

if __name__ == '__main__':
    logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s.%(msecs)03d | %(levelname)s: %(message)s',
    datefmt='%H:%M:%S',
)
    
    asyncio.run(main())