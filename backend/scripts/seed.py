import asyncio
import json
from pathlib import Path

from app.database import engine
from app.models import District, Grade, Metric, Region, Weight
from sqlalchemy import delete, insert, select

SEED_DIR = Path(__file__).resolve().parent.parent / 'data' / 'seed'

DIRECT_SEEDS = {'metrics.json': Metric,
              'grades.json': Grade,
              'districts.json': District
              }

MODELS_TO_CLEAR = (Weight, Region, District, Grade, Metric)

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
    async with engine.begin() as conn:
        for model in MODELS_TO_CLEAR:
            await conn.execute(delete(model))
        await seed_direct_tables(conn)
        await seed_dependent_tables(conn)

if __name__ == '__main__':
    asyncio.run(main())