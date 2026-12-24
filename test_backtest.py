import pytest
import sqlite3
from datetime import date
from backtest import decide, profit, run_backtest, best_possible, load_day


def test_battery_carries_over_between_days():
    full = False
    cash = 0
    prices_1 = [45, 60, 35]
    prices_2 = [70, 100]

    actions, full = decide(prices=prices_1, mean=55, full=full)
    cash = profit(actions=actions, prices=prices_1, cash=cash)
    print(f"day 1 profit:{cash:.2f}, full status:{full}")
    assert full is True

    actions, full = decide(prices=prices_2, mean=55, full=full)
    cash = profit(actions=actions, prices=prices_2, cash=cash)
    print(f"day 2 profit:{cash:.2f}, full status:{full}")
    assert full is False

    assert round(cash, 2) == 18

def test_run_backtest():
    db = sqlite3.connect("prices.db")
    assert run_backtest(db, date(2026, 12, 22), date(2026, 12, 23)) == pytest.approx(-117.32, abs=0.01)

def test_best_possible():
    assert best_possible([50, 30, 80, 40, 90]) == pytest.approx(83, abs=0.01)
    assert best_possible([45, 60, 35, 70, 100]) == pytest.approx(64, abs=0.01)
    
def test_best_possible_db():
    db = sqlite3.connect("prices.db")
    assert best_possible(load_day(db, date(2026, 12, 22))) == pytest.approx(25.12, abs=0.01)
