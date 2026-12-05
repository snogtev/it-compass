import asyncio
import json
from pathlib import Path

from app.database import Base, engine
from app.models import District, Grade, Metric, Region, Weight
from sqlalchemy import insert, select

SEED_DIR = Path(__file__).resolve().parent.parent / 'data' / 'seed'

SEED_FILES = {'metrics.json': Metric,
              'grades.json': Grade,
              'districts.json': District
              }

async def main():
    async with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(table.delete())

        for file, table in SEED_FILES.items():
            content = (SEED_DIR / file).read_text(encoding='utf-8')
            data = json.loads(content)

            columns = insert(table).values(data)
            await conn.execute(columns)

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
        
    print('Справочные таблицы успешно заполнены.')


if __name__ == '__main__':
    asyncio.run(main())