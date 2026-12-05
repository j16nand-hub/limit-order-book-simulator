import time
from sim import simulate

start = time.perf_counter()
simulate(100_000)
print(f"{100_000 / (time.perf_counter() - start):,.0f} events per second")
