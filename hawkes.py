import math
import random


def hawkes_times(n, mu=2.0, alpha=0.8, beta=1.2, seed=1):
    rng, t, excess, out = random.Random(seed), 0.0, 0.0, []
    while len(out) < n:
        upper = mu + excess
        wait = rng.expovariate(upper)
        t += wait
        excess *= math.exp(-beta * wait)
        if rng.random() <= (mu + excess) / upper:
            out.append(t)
            excess += alpha
    return out
    