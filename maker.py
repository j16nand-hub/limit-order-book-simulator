import math
import random
from engine import Order, OrderBook


def run(strategy="fixed", steps=5000, latency=0, seed=7, gamma=0.01, sigma=0.5, k=1.5):
    rng, book = random.Random(seed), OrderBook()
    cash, inv, mid, history, mids, next_id, seen = 0.0, 0, 100.0, [], [], 0, 0
    mine = {}
    for step in range(steps):
        mids.append(mid)
        old_mid = mids[max(0, step - latency)]
        for oid in list(mine):
            book.cancel(oid)
        mine.clear()

        if strategy == "fixed":
            centre, half = old_mid, 0.5
        else:
            left = 1 - step / steps
            centre = old_mid - inv * gamma * (sigma ** 2) * left * 100
            half = (gamma * (sigma ** 2) * left * 100 + 2 / gamma * math.log(1 + gamma / k)) / 2

        for side, price in (("buy", centre - half), ("sell", centre + half)):
            next_id += 1
            mine[next_id] = side
            book.add(Order(next_id, side, 1, round(price, 2)))

        next_id += 1
        side = rng.choice(["buy", "sell"])
        quote = book.best_ask() if side == "buy" else book.best_bid()
        if quote is not None and rng.random() < math.exp(-k * abs(quote - mid)):
            book.add(Order(next_id, side, 1))

        for price, qty, maker_id, _ in book.trades[seen:]:
            if maker_id in mine:
                sign = 1 if mine[maker_id] == "buy" else -1
                inv += sign * qty
                cash -= sign * qty * price
        seen = len(book.trades)
        mid += rng.gauss(0, sigma * 0.2)
        history.append((step, cash + inv * mid, inv))
    return history
    