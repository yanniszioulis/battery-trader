import sqlite3
from datetime import date, timedelta
import requests

URL = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index"

def get_day(day):
    params = {
        "from": f"{day}T00:00Z",
        "to": f"{day}T23:30Z",
        "dataProviders": "APXMIDP",
        "format": "json",
    }
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()
    return [(row["startTime"], row["price"]) for row in response.json()["data"]]


def ingest_range(db, start, end):
    day = start
    while day <= end:
        rows = get_day(str(day)) 
        print(f"date: {day}, no of rows:{len(rows)}")              
        day += timedelta(days=1)
        db.executemany("INSERT OR REPLACE INTO prices VALUES (?, ?)", rows)
        db.commit()



def main():
    start = date(2026, 11, 23)
    end = date(2026, 12, 23)

    db = sqlite3.connect("prices.db")  
    db.execute("CREATE TABLE IF NOT EXISTS prices (dateTime TEXT PRIMARY KEY, price FLOAT)")

    ingest_range(db, start=start, end=end)


if __name__ == "__main__":
    main()

