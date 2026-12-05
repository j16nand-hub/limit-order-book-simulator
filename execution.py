from engine import Order, OrderBook


def fresh_book():
    book = OrderBook()
    for i in range(1, 51):
        book.add(Order(i, "sell", 20, 100 + i * 0.01))
    return book


def execute(slices):
    cost = qty = 0
    for n, size in enumerate(slices):
        book = fresh_book()
        book.add(Order(1000 + n, "buy", size), tif="IOC")
        cost += sum(p * q for p, q, *_ in book.trades)
        qty += sum(q for _, q, *_ in book.trades)
    return (cost / qty - 100.01) / 100.01 * 10_000


def twap(total, n):
    return [total // n + (i < total % n) for i in range(n)]


def vwap(total, volume_profile):
    s = sum(volume_profile)
    out = [int(total * v / s) for v in volume_profile]
    out[-1] += total - sum(out)
    return out


if __name__ == "__main__":
    print("All at once:", round(execute([500]), 2))
    print("TWAP:", round(execute(twap(500, 10)), 2))
    print("VWAP:", round(execute(vwap(500, [18, 12, 9, 7, 6, 6, 7, 9, 11, 15])), 2))
    