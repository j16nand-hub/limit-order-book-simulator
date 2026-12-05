from collections import deque
from dataclasses import dataclass


@dataclass
class Order:
    id: int
    side: str          # "buy" or "sell"
    qty: int
    price: float = None  # None means market order (take whatever price is available)


class OrderBook:
    def __init__(self):
        self.bids = {}    # price -> deque of buy Orders
        self.asks = {}    # price -> deque of sell Orders
        self.orders = {}  # order id -> resting Order
        self.trades = []  # list of (price, qty, maker_id, taker_id)

    def best_bid(self):
        return max(self.bids) if self.bids else None

    def best_ask(self):
        return min(self.asks) if self.asks else None

    def _crosses(self, o, price):
        if o.price is None:
            return True
        return o.price >= price if o.side == "buy" else o.price <= price

    def _available(self, o):
        book = self.asks if o.side == "buy" else self.bids
        return sum(x.qty for p, q in book.items() if self._crosses(o, p) for x in q)

    def add(self, o, tif="GTC"):
        # GTC: leave leftover in book | IOC: fill now, drop leftover | FOK: fill all or nothing
        if tif == "FOK" and self._available(o) < o.qty:
            return

        book = self.asks if o.side == "buy" else self.bids
        while o.qty and book:
            price = self.best_ask() if o.side == "buy" else self.best_bid()
            if not self._crosses(o, price):
                break

            maker = book[price][0]
            fill = min(o.qty, maker.qty)
            o.qty -= fill
            maker.qty -= fill
            self.trades.append((price, fill, maker.id, o.id))

            if maker.qty == 0:
                self.cancel(maker.id)

        if o.qty and tif == "GTC" and o.price is not None:
            side_book = self.bids if o.side == "buy" else self.asks
            side_book.setdefault(o.price, deque()).append(o)
            self.orders[o.id] = o

    def cancel(self, order_id):
        o = self.orders.pop(order_id, None)
        if o is None:
            return False
        side_book = self.bids if o.side == "buy" else self.asks
        if o.price in side_book and o in side_book[o.price]:
            side_book[o.price].remove(o)
            if not side_book[o.price]:
                del side_book[o.price]
        return True

    def modify(self, order_id, qty, price):
        # Cancel and re-add: loses spot at the front of the line
        side = self.orders[order_id].side
        self.cancel(order_id)
        self.add(Order(order_id, side, qty, price))