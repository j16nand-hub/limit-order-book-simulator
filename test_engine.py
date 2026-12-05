from engine import Order, OrderBook


def test_time_priority():
    b = OrderBook()
    b.add(Order(1, "sell", 5, 101))
    b.add(Order(2, "sell", 5, 101))
    b.add(Order(3, "buy", 7, 101))
    assert b.trades == [(101, 5, 1, 3), (101, 2, 2, 3)]


def test_price_priority_and_rest():
    b = OrderBook()
    b.add(Order(1, "sell", 5, 102))
    b.add(Order(2, "sell", 5, 101))
    b.add(Order(3, "buy", 12, 102))
    assert [t[0] for t in b.trades] == [101, 102]
    assert b.best_bid() == 102


def test_ioc_fok_market_cancel():
    b = OrderBook()
    b.add(Order(1, "sell", 5, 101))
    b.add(Order(2, "buy", 10, 101), tif="FOK")
    assert not b.trades
    b.add(Order(3, "buy", 10, 101), tif="IOC")
    assert b.best_bid() is None and b.best_ask() is None
    b.add(Order(4, "buy", 5, 99))
    assert b.cancel(4) and not b.cancel(4)
    b.add(Order(5, "sell", 5))
    assert not b.orders
    