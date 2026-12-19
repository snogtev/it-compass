import asyncio
import json
import logging
from pathlib import Path

from app.database import engine
from app.models import District, Grade, Metric, Region, Weight
from sqlalchemy import delete, insert, select

logger = logging.getLogger(__name__)

SEED_DIR = Path(__file__).resolve().parent.parent / 'data' / 'seed'

DIRECT_SEEDS = {'metrics.json': Metric,
              'grades.json': Grade,
              'districts.json': District
              }

REFERENCE_MODELS = (Weight, Region, District, Grade, Metric)

async def clear_reference_tables(conn):
     for model in REFERENCE_MODELS:
         await conn.execute(delete(model))

async def seed_direct_tables(conn):
    for file, table in DIRECT_SEEDS.items():
        content = (SEED_DIR / file).read_text(encoding='utf-8')
        data = json.loads(content)

        columns = insert(table).values(data)
        await conn.execute(columns)

async def seed_dependent_tables(conn):
    metric_map = dict((await conn.execute(select(Metric.slug, Metric.id))).all())
    grade_map = dict((await conn.execute(select(Grade.slug, Grade.id))).all())
    district_map = dict((await conn.execute(select(District.slug, District.id))).all())

    content = (SEED_DIR / 'weights.json').read_text(encoding='utf-8')
    data = json.loads(content)

    columns = [
        {
            'grade_id': grade_map[item['grade']],
            'metric_id': metric_map[metric],
            'weight': weight
        }
        for item in data
        for metric, weight in item['weights'].items()
    ]

    await conn.execute(insert(Weight).values(columns))

    content = (SEED_DIR / 'regions.json').read_text(encoding='utf-8')
    data = json.loads(content)

    for item in data:
        item['district_id'] = district_map[item.pop('district')]

    columns = insert(Region).values(data)
    await conn.execute(columns)


async def main():
    try:
        async with engine.begin() as conn:
            await clear_reference_tables(conn)
            logger.info('Существующие записи в справочных таблицах очищены')

            await seed_direct_tables(conn)
            logger.info('Родительские справочные таблицы заполнены')

            await seed_dependent_tables(conn)
            logger.info('Зависимые справочные таблицы заполнены')
    except ConnectionRefusedError:
        logger.error('Не удалось установить соединение с PostgreSQL')

if __name__ == '__main__':
    logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s.%(msecs)03d | %(levelname)s: %(message)s',
    datefmt='%H:%M:%S',
)
    
    asyncio.run(main())