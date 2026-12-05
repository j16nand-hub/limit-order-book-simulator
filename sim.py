import random
from engine import Order, OrderBook


def simulate(n=10_000, seed=42):
    rng = random.Random(seed)
    book, t, rows = OrderBook(), 0.0, []
    for i in range(n):
        t += rng.expovariate(10)
        side = rng.choice(["buy", "sell"])
        qty = rng.randint(1, 10)
        u = rng.random()
        if u < 0.6:
            offset = rng.randint(-1, 5)
            price = 100 - offset if side == "buy" else 100 + offset
            book.add(Order(i, side, qty, price))
        elif u < 0.75:
            book.add(Order(i, side, qty))
        elif book.orders:
            book.cancel(rng.choice(list(book.orders)))
        bid, ask = book.best_bid(), book.best_ask()
        if bid is not None and ask is not None:
            rows.append((t, bid, ask, ask - bid))
    return book, rows
    