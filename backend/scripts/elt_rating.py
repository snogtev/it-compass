import csv
from pathlib import Path

import httpx

CSV_DIR = Path(__file__).resolve().parent.parent / 'data' 
URL = 'https://docs.google.com/spreadsheets/d/1lIBTPfrnWqKXFGtRRADZOQvK1OPc1kHU6KBLiLMRR1s/export?gid=0&format=csv'

HEADER_ROW_IDX = 0
SOURCE_ROW_IDX = 2

def main():
    r = httpx.get(URL, follow_redirects=True)
    r.raise_for_status()
    with open(CSV_DIR / 'rating.csv', 'wb') as f:
        f.write(r.content)

    with open(CSV_DIR / 'rating.csv', 'r') as f:
        rows = list(csv.reader(f))
    del rows[SOURCE_ROW_IDX]
    del rows[HEADER_ROW_IDX]

    with open(CSV_DIR / 'rating.csv', 'w') as f:
        csv.writer(f).writerows(rows)
        print('g')


if __name__ == '__main__':
    main()