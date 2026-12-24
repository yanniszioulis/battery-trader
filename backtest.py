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

def best_possible(prices):
    best_full = float("-inf")
    best_empty = 0

    for price in prices:
        empty_tmp = max(best_empty, best_full + price*KEEP)
        best_full = max(best_full, best_empty - price)
        best_empty = empty_tmp
    return max(best_empty, best_full)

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
    start = date(2026, 11, 24)
    end = date(2026, 12, 23)
    print(run_backtest(db, start, end))
    day = start
    prices = []
    while day <= end:
        prices += load_day(db, day)
        day += timedelta(days=1)
    print(best_possible(prices))


if __name__ == "__main__":
    main()
