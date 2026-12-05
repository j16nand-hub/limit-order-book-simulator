
What it does: Limit Order Simulator nwith front end and 3 options of GTC/IOC/FOK
GTC (Good 'Til Cancelled): If your limit order isn't completely filled immediately, the leftover shares stay sitting ("resting") in the order book waiting for a future match until you cancel them.

IOC (Immediate or Cancel): Fill as much of the order as possible right away at acceptable prices, and immediately cancel/drop any leftover shares that couldn't be filled.

FOK (Fill or Kill): All-or-nothing—if the entire order quantity can't be filled right away, cancel the whole thing and execute zero shares.

How to run it: The commands people type (pip install pytest matplotlib, pytest, python bench.py, python execution.py, python charts.py).

Design choices: Best price goes first, same price goes in line order (first in, first out).

Results: Mention spread.png, pnl.png, and what you saw when running the code.

Limitations & next steps:TBD

