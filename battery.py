import sqlite3
from datetime import date, timedelta

import pandas as pd
import requests

URL = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index"
KEEP = 0.9

def get_day(day):
    params = {
        "from": f"{day}T00:00Z",
        "to": f"{day}T23:30Z",
        "dataProviders": "APXMIDP",
        "format": "json",
    }
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()  # stop with an error if the request failed
    # print(response.status_code)
    # data = response.json()
    # print(type(data))
    # print(data.keys())
    # print(data["metadata"])
    return [(row["startTime"], row["price"]) for row in response.json()["data"]]

def profit(actions, prices, cash):
    zipped = zip(actions, prices)

    for action, price in zipped:
        if (action == "buy"):
            cash -= price
            print(f"buy {price:.2f}")
        elif (action == "sell"):
            cash += KEEP * price
            print(f"sell {price:.2f}")

    return cash

def decide(prices, mean, full):
    actions = []

    for price in prices:
        if (price < mean) and not full:
            actions.append('buy')
            full = True
        elif ((price * KEEP) > mean) and full:
            actions.append('sell')
            full = False
        else:
            actions.append('wait')
    # print(actions)
    return actions, full

def main():
    # twenty2nd = sorted(get_day('2026-12-22'))
    # twenty1st = sorted(get_day('2026-12-21'))
    # print(twenty1st[:3])
    # print(twenty2nd[:3])

    # prices = [n for _, n in twenty2nd]
    # mean = sum(n for _,n in twenty1st)/ len(twenty1st)
    # print(f"mean {mean:.2f}")
    # print(profit(decide(prices, mean), prices))

    full = False
    cash = 0
    prices_1 = [45, 60, 35]
    prices_2 = [70, 100]

    actions, full = decide(prices=prices_1, mean=55, full=full)
    cash = profit(actions=actions, prices=prices_1, cash=cash)
    print(f"day 1 profit:{cash:.2f}, full status:{full}")
    actions, full = decide(prices=prices_2, mean=55, full=full)
    cash = profit(actions=actions, prices=prices_2, cash=cash)
    print(f"day 2 profit:{cash:.2f}, full status:{full}")

    print("\n ACTUAL DAYS \n")
    cash = 0
    full = False
    twenty1st = sorted(get_day('2026-12-21'))
    twenty2nd = sorted(get_day('2026-12-22'))
    twenty3rd = sorted(get_day('2026-12-23'))
    mean21 = sum(n for _,n in twenty1st)/ len(twenty1st)
    mean22 = sum(n for _,n in twenty2nd)/ len(twenty2nd)
    prices22 = [n for _, n in twenty2nd]
    prices23 = [n for _, n in twenty3rd]

    actions, full = decide(prices=prices22, mean=mean21, full=full)
    cash = profit(actions=actions, prices=prices22, cash=cash)

    print(f"22nd profit:{cash:.2f}, full status:{full}")

    actions, full = decide(prices=prices23, mean=mean22, full=full)
    cash = profit(actions=actions, prices=prices23, cash=cash)

    print(f"23rd profit:{cash:.2f}, full status:{full}")

    if full:
        print(f"ended full: total profit = {cash + KEEP*prices23[-1]}")


if __name__ == "__main__":
    main()
