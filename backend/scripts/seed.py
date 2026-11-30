import asyncio
import json
from pathlib import Path

import anyio
from app.database import Base, engine
from app.models import Grade, Metric, Region, Weight
from sqlalchemy import insert, select

SEED_DIR = Path(__file__).resolve().parent.parent / 'data' / 'seed'

SEED_FILES = {'regions.json': Region,
              'metrics.json': Metric,
              'grades.json': Grade,
              'weights.json': Weight
              }

async def main():
    async with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(table.delete())

        for file, table in list(SEED_FILES.items())[:3]:
            async with await anyio.open_file(SEED_DIR / file) as f:
                content = await f.read()
                data = json.loads(content)

            columns = insert(table).values(data)
            await conn.execute(columns)

        file, table = list(SEED_FILES.items())[3]
        metric_map = dict((await conn.execute(select(Metric.slug, Metric.id))).all())
        grade_map = dict((await conn.execute(select(Grade.slug, Grade.id))).all())

        async with await anyio.open_file(SEED_DIR / file) as f:
            content = await f.read()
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

        await conn.execute(insert(table).values(columns))
        
    print('Справочные таблицы успешно заполнены.')



if __name__ == '__main__':
    asyncio.run(main())