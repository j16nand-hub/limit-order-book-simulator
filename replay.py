import csv
from collections import deque
from engine import Order, OrderBook


def replay(path):
    book = OrderBook()
    with open(path) as f:
        for row in csv.reader(f):
            t, kind, oid, size, price, direction = row[:6]
            kind, oid, size = int(kind), int(oid), int(size)
            if kind == 1:
                side = "buy" if int(direction) == 1 else "sell"
                o = Order(oid, side, size, int(price) / 10_000)
                levels = book.bids if side == "buy" else book.asks
                levels.setdefault(o.price, deque()).append(o)
                book.orders[oid] = o
            elif kind in (2, 4) and oid in book.orders:
                book.orders[oid].qty -= size
                if book.orders[oid].qty <= 0:
                    book.cancel(oid)
            elif kind == 3:
                book.cancel(oid)
            yield float(t), book.best_bid(), book.best_ask()
            