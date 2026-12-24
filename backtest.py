import sqlite3
from datetime import date, timedelta


KEEP = 0.9


def load_day(db, day):

    rows = db.execute(
        "SELECT price FROM prices WHERE dateTime LIKE ? ORDER BY dateTime",
        (f"{str(day)}%",),
    ).fetchall()

    return [row[0] for row in rows]
 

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
    return actions, full

def run_backtest(db, start, end):
    cash = 0
    full = False
    day = start
    init_prices = load_day(db, start - timedelta(days=1))
    mean = sum(init_prices) / len(init_prices)

    while day <= end:
        prices = load_day(db, day)

        actions, full = decide(prices=prices, mean=mean, full=full)
        cash = profit(actions=actions, prices=prices, cash=cash)

        print(f"{day}, cash so far:{cash:.2f}")

        mean = sum(prices) / len(prices)
        day += timedelta(days=1)
    if full:
        cash += KEEP * prices[-1]
    return cash

def main():
    db = sqlite3.connect("prices.db")
    cash = 0
    full = False
    twenty1st = load_day(db, '2026-12-21')
    twenty2nd = load_day(db, '2026-12-22')
    twenty3rd = load_day(db, '2026-12-23')
    mean21 = sum(twenty1st)/ len(twenty1st)
    mean22 = sum(twenty2nd)/ len(twenty2nd)
    prices22 = twenty2nd
    prices23 = twenty3rd

    actions, full = decide(prices=prices22, mean=mean21, full=full)
    cash = profit(actions=actions, prices=prices22, cash=cash)

    print(f"22nd profit:{cash:.2f}, full status:{full}")

    actions, full = decide(prices=prices23, mean=mean22, full=full)
    cash = profit(actions=actions, prices=prices23, cash=cash)

    print(f"23rd profit:{cash:.2f}, full status:{full}")

    if full:
        print(f"ended full: total profit = {cash + KEEP*prices23[-1]}")

    print(run_backtest(db, date(2026, 12, 22), date(2026, 12, 23)))


if __name__ == "__main__":
    main()
