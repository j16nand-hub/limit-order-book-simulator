import matplotlib.pyplot as plt
from sim import simulate
from maker import run

_, rows = simulate()
plt.plot([r[0] for r in rows], [r[3] for r in rows])
plt.xlabel("Time (s)")
plt.ylabel("Spread")
plt.savefig("spread.png")
plt.close()

for name in ("fixed", "as"):
    h = run(name)
    plt.plot([x[0] for x in h], [x[1] for x in h], label=name)
plt.xlabel("Step")
plt.ylabel("PnL")
plt.legend()
plt.savefig("pnl.png")
plt.close()