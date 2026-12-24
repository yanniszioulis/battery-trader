import pytest
from backtest import decide, profit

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
