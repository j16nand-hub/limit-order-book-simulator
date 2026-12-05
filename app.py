import streamlit as st
import pandas as pd
from engine import Order, OrderBook
from sim import simulate
from maker import run as run_maker
from execution import execute, twap, vwap

st.set_page_config(page_title="Limit Order Book Simulator", layout="wide")
st.title("Limit Order Book Simulator")

tab1, tab2, tab3, tab4 = st.tabs([
    "Interactive Order Book",
    "Order Flow Simulation",
    "Market Making",
    "Execution (TWAP vs VWAP)",
])

# --- TAB 1: Interactive Order Book ---
with tab1:
    st.subheader("Place & Cancel Orders Live")
    if "book" not in st.session_state:
        st.session_state.book = OrderBook()
        st.session_state.next_id = 1

    book = st.session_state.book

    col_form, col_book = st.columns([1, 2])
    with col_form:
        side = st.selectbox("Side", ["buy", "sell"])
        order_type = st.selectbox("Order Type", ["Limit", "Market"])
        tif = st.selectbox("Time in Force", ["GTC", "IOC", "FOK"])
        qty = st.number_input("Quantity", min_value=1, max_value=1000, value=10)
        price = None
        if order_type == "Limit":
            price = st.number_input("Price", min_value=0.01, value=100.0, step=0.5)

        if st.button("Submit Order", type="primary"):
            book.add(Order(st.session_state.next_id, side, int(qty), price), tif=tif)
            st.session_state.next_id += 1
            st.rerun()

        if book.orders:
            cancel_id = st.selectbox("Resting Order ID to Cancel", list(book.orders.keys()))
            if st.button("Cancel Selected Order"):
                book.cancel(cancel_id)
                st.rerun()

        if st.button("Reset Book"):
            st.session_state.book = OrderBook()
            st.session_state.next_id = 1
            st.rerun()

    with col_book:
        m1, m2, m3 = st.columns(3)
        bid, ask = book.best_bid(), book.best_ask()
        m1.metric("Best Bid", f"{bid:.2f}" if bid is not None else "—")
        m2.metric("Best Ask", f"{ask:.2f}" if ask is not None else "—")
        m3.metric("Spread", f"{(ask - bid):.2f}" if (bid is not None and ask is not None) else "—")

        b_col, a_col = st.columns(2)
        with b_col:
            st.markdown("**Bids (Buy Orders)**")
            bid_rows = [
                {"Order ID": o.id, "Price": p, "Qty": o.qty}
                for p in sorted(book.bids.keys(), reverse=True)
                for o in book.bids[p]
            ]
            st.dataframe(pd.DataFrame(bid_rows), use_container_width=True, hide_index=True)

        with a_col:
            st.markdown("**Asks (Sell Orders)**")
            ask_rows = [
                {"Order ID": o.id, "Price": p, "Qty": o.qty}
                for p in sorted(book.asks.keys())
                for o in book.asks[p]
            ]
            st.dataframe(pd.DataFrame(ask_rows), use_container_width=True, hide_index=True)

        st.markdown("**Executed Trades**")
        if book.trades:
            trades_df = pd.DataFrame(book.trades, columns=["Price", "Qty", "Maker ID", "Taker ID"])
            st.dataframe(trades_df, use_container_width=True, hide_index=True)
        else:
            st.info("No trades executed yet. Add crossing buy and sell orders to see matches.")

# --- TAB 2: Poisson Order Flow Simulation ---
with tab2:
    st.subheader("Simulated Order Flow & Spread")
    n_events = st.slider("Number of Order Events", 500, 20_000, 5_000, step=500)
    seed = st.number_input("Random Seed", value=42, step=1)
    sim_book, rows = simulate(n=n_events, seed=int(seed))

    c1, c2 = st.columns(2)
    c1.metric("Total Trades Executed", len(sim_book.trades))
    c2.metric("Resting Orders Left", len(sim_book.orders))

    if rows:
        df_rows = pd.DataFrame(rows, columns=["Time", "Best Bid", "Best Ask", "Spread"]).set_index("Time")
        st.line_chart(df_rows[["Best Bid", "Best Ask"]])
        st.line_chart(df_rows[["Spread"]])

# --- TAB 3: Market Making ---
with tab3:
    st.subheader("Fixed Spread vs. Avellaneda-Stoikov Market Making")
    steps = st.slider("Simulation Steps", 500, 10_000, 5_000, step=500)
    latency = st.slider("Latency (steps delay)", 0, 20, 0)
    gamma = st.slider("Risk Aversion (gamma)", 0.001, 0.10, 0.01, step=0.005, format="%.3f")

    hist_fixed = run_maker("fixed", steps=steps, latency=latency, gamma=gamma)
    hist_as = run_maker("as", steps=steps, latency=latency, gamma=gamma)

    pnl_df = pd.DataFrame({
        "Step": [x[0] for x in hist_fixed],
        "Fixed Spread PnL": [x[1] for x in hist_fixed],
        "Avellaneda-Stoikov PnL": [x[1] for x in hist_as],
    }).set_index("Step")

    inv_df = pd.DataFrame({
        "Step": [x[0] for x in hist_fixed],
        "Fixed Inventory": [x[2] for x in hist_fixed],
        "Avellaneda-Stoikov Inventory": [x[2] for x in hist_as],
    }).set_index("Step")

    st.markdown("**Profit & Loss (PnL)**")
    st.line_chart(pnl_df)
    st.markdown("**Inventory Over Time**")
    st.line_chart(inv_df)

# --- TAB 4: Execution Analysis ---
with tab4:
    st.subheader("Slippage Comparison (in basis points)")
    total_qty = st.slider("Total Shares to Buy", 100, 1000, 500, step=50)
    n_slices = st.slider("TWAP Slices", 2, 20, 10)

    slip_all = round(execute([total_qty]), 2)
    slip_twap = round(execute(twap(total_qty, n_slices)), 2)
    slip_vwap = round(execute(vwap(total_qty, [18, 12, 9, 7, 6, 6, 7, 9, 11, 15])), 2)

    e1, e2, e3 = st.columns(3)
    e1.metric("All at Once (bps)", slip_all)
    e2.metric("TWAP (bps)", slip_twap)
    e3.metric("VWAP (bps)", slip_vwap)