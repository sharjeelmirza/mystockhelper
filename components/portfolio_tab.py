# components/portfolio_tab.py
# FINAL: CASH ACCOUNT + CashBalance = Buying Power + FULL DEBUG + Copy Summary
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import asyncio
import os
import json

# --------------------------------------------------------------
# 0. CONFIG
# --------------------------------------------------------------
def load_config():
    cfg_path = "config.json"
    default = {
        "threshold_normal_pct": 5.0,
        "threshold_large_pct": 15.0,
        "buying_power_multiplier": 4.0,
        "row_colors": {
            "loss_normal":   "#ffcccc",
            "loss_large":    "#ff8a80",
            "profit_normal": "#e0e0e0",
            "profit_large":  "#bdbdbd",
            "even":          "#e6f3ff",
            "odd":           "#ffffff"
        }
    }
    if not os.path.exists(cfg_path):
        print(f"[WARN] {cfg_path} not found – using defaults")
        return default
    try:
        with open(cfg_path, "r") as f:
            user_cfg = json.load(f)
        cfg = {**default, **user_cfg}
        cfg["row_colors"] = {**default["row_colors"], **user_cfg.get("row_colors", {})}
        return cfg
    except Exception as e:
        print(f"[ERROR] Failed to parse {cfg_path}: {e}")
        return default

CONFIG = load_config()
THRESH_N = CONFIG["threshold_normal_pct"]
THRESH_L = CONFIG["threshold_large_pct"]
BUYING_POWER_MULT = CONFIG.get("buying_power_multiplier", 4.0)
C_LOSS_N   = CONFIG["row_colors"]["loss_normal"]
C_LOSS_L   = CONFIG["row_colors"]["loss_large"]
C_PROFIT_N = CONFIG["row_colors"]["profit_normal"]
C_PROFIT_L = CONFIG["row_colors"]["profit_large"]
C_EVEN     = CONFIG["row_colors"]["even"]
C_ODD      = CONFIG["row_colors"]["odd"]

# --------------------------------------------------------------
# 1. EVENT LOOP
# --------------------------------------------------------------
print("[DEBUG] Setting up event loop...")
try:
    loop = asyncio.get_event_loop()
    if loop.is_closed():
        raise RuntimeError
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
print("[DEBUG] Event loop ready.")

from ib_insync import IB

# --------------------------------------------------------------
# 2. FETCH PORTFOLIO – CASH ACCOUNT: CashBalance = Buying Power
# --------------------------------------------------------------
def fetch_portfolio():
    print("\n" + "="*60)
    print("[DEBUG] fetch_portfolio() called")
    print("="*60)
    ib = IB()
    try:
        print(f"[DEBUG] Connecting to IBKR: 127.0.0.1:7497 (clientId=1)")
        ib.connect("127.0.0.1", 7497, clientId=1, timeout=15)
        print(f"[DEBUG] Connected: {ib.isConnected()}")

        # === POSITIONS ===
        raw = ib.positions()
        print(f"[DEBUG] Raw positions count: {len(raw)}")
        rows = []
        for i, pos in enumerate(raw):
            qty = pos.position
            contract = pos.contract
            ib.qualifyContracts(contract)
            symbol = contract.symbol
            try:
                bars = ib.reqHistoricalData(contract, '', '2 D', '1 day', 'TRADES', True, 1)
                last_close = bars[-1].close if bars else pos.avgCost
            except Exception as e:
                print(f"[WARN] No price for {symbol}: {e}")
                last_close = pos.avgCost

            market_val = last_close * qty
            unrealized = (last_close - pos.avgCost) * qty
            cost_basis = pos.avgCost * qty
            unrealized_pct = (unrealized / cost_basis * 100) if cost_basis != 0 else 0.0

            row = {
                "Symbol": symbol,
                "Shares": int(qty),
                "Avg Cost": pos.avgCost,
                "Market Price": last_close,
                "Market Value": market_val,
                "Unrealized P&L": unrealized,
                "Unrealized P&L %": unrealized_pct,
                "Avg-Down Shares": 0,
                "Cost": "N/A",
                "Buy Shares": 0,
                "Buy Price": last_close,
                "New Avg Price": ""
            }
            rows.append(row)
            print(f"[DEBUG] POS {i}: {symbol} | {qty} shares | Avg: ${pos.avgCost:.4f} | Last: ${last_close:.4f} | P&L: ${unrealized:+,.2f}")

        pos_df = pd.DataFrame(rows)
        if pos_df.empty:
            print("[DEBUG] No positions found. Using empty DataFrame.")
            pos_df = pd.DataFrame(columns=[
                "Symbol","Shares","Avg Cost","Market Price","Market Value",
                "Unrealized P&L","Unrealized P&L %","Avg-Down Shares","Cost",
                "Buy Shares","Buy Price","New Avg Price"
            ]).astype({
                "Shares": "int64", "Avg Cost": "float64", "Market Price": "float64",
                "Market Value": "float64", "Unrealized P&L": "float64", "Unrealized P&L %": "float64",
                "Avg-Down Shares": "int64", "Cost": "object", "Buy Shares": "int64",
                "Buy Price": "float64", "New Avg Price": "object"
            })

        # === ACCOUNT SUMMARY ===
        print("\n[DEBUG] Fetching accountSummary()...")
        summ = ib.accountSummary()
        print(f"[DEBUG] Total accountSummary entries: {len(summ)}")
        summ_df = pd.DataFrame(summ)

        # Print full summary
        print("\n[DEBUG] FULL ACCOUNT SUMMARY:")
        for _, row in summ_df.iterrows():
            print(f"  → {row['tag']:25} | {row['value']:>15} | Currency: {row['currency']} | Account: {row['account']}")

        # ------------------------------------------------------------------
        # AUTO-DETECT PRIMARY CURRENCY + KEY VALUES
        # ------------------------------------------------------------------
        def get_tag(tag: str, currency: str = None, default=0.0):
            filt = summ_df['tag'] == tag
            if currency:
                filt = filt & (summ_df['currency'] == currency)
            try:
                return float(summ_df.loc[filt, 'value'].iloc[0])
            except Exception:
                return default

        # 1. Primary currency → from NetLiquidationByCurrency
        nl_row = summ_df[summ_df['tag'] == 'NetLiquidationByCurrency']
        if not nl_row.empty:
            primary_currency = nl_row.iloc[0]['currency']
            net_liquid       = float(nl_row.iloc[0]['value'])
            print(f"[DEBUG] PRIMARY CURRENCY = {primary_currency} | NetLiquidation = {net_liquid:,.2f}")
        else:
            primary_currency = summ_df['currency'].iloc[0] if not summ_df.empty else "BASE"
            net_liquid = get_tag('NetLiquidation', primary_currency, 0.0)
            print(f"[WARN] NetLiquidationByCurrency missing → using NetLiquidation ({primary_currency}) = {net_liquid:,.2f}")

        # 2. CASH ACCOUNT: TotalCashValue (total cash), CashBalance (settled/available)
        total_cash_value = get_tag('TotalCashValue', primary_currency, 0.0)
        cash_balance     = get_tag('CashBalance', primary_currency, 0.0)

        print(f"[DEBUG] TotalCashValue ({primary_currency}) = {total_cash_value:,.2f}")
        print(f"[DEBUG] CashBalance     ({primary_currency}) = {cash_balance:,.2f}")

        # 3. Buying Power → CASH ACCOUNT = CashBalance (settled cash)
        buying_power = cash_balance
        print(f"[DEBUG] Buying Power (CASH ACCOUNT) = CashBalance = {buying_power:,.2f}")

        ib.disconnect()
        print(f"[DEBUG] Disconnected from IBKR.")
        print("="*60 + "\n")

        return pos_df, summ_df, net_liquid, total_cash_value, buying_power, cash_balance

    except Exception as e:
        print(f"[FATAL ERROR] {e}")
        messagebox.showerror("IBKR Error", f"Failed: {e}")
        if 'ib' in locals() and ib.isConnected():
            ib.disconnect()
        return pd.DataFrame(), pd.DataFrame(), 0.0, 0.0, 0.0, 0.0

# --------------------------------------------------------------
# 3. CALCULATE AVG-DOWN
# --------------------------------------------------------------
def calc_avg_down(shares, avg_cost, market_price, recover_pct):
    if recover_pct <= 0 or market_price <= 0:
        return "N/A", "N/A"
    target_avg = avg_cost * (1 - recover_pct / 100.0)
    if market_price >= avg_cost:
        return "Profit", "N/A"
    if market_price >= target_avg:
        return "Done", "N/A"
    extra = max(0, int(shares * (avg_cost - target_avg) / (target_avg - market_price) + 0.5))
    cost = extra * market_price
    return extra, f"${cost:,.2f}"

# --------------------------------------------------------------
# 4. EXPORT
# --------------------------------------------------------------
def export_portfolio(pos_df, summ_df):
    if pos_df.empty:
        messagebox.showwarning("No Data", "Nothing to export.")
        return
    f = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
    if not f: return
    try:
        with pd.ExcelWriter(f, engine='openpyxl') as writer:
            pos_df.to_excel(writer, sheet_name="Positions", index=False)
            if not summ_df.empty:
                summ_df.to_excel(writer, sheet_name="Summary", index=False)
        messagebox.showinfo("Done", f"Saved:\n{f}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# --------------------------------------------------------------
# 5. APPLY CSS
# --------------------------------------------------------------
def apply_css(tree):
    style = ttk.Style()
    if not os.path.exists("style.css"): return
    try:
        with open("style.css", "r") as f:
            for line in f.read().splitlines():
                line = line.strip()
                if not line or line.startswith('#') or ':' not in line: continue
                key, val = line.split(':', 1)
                key, val = key.strip(), val.strip().strip(';')
                if key == 'rowheight':
                    style.configure('Treeview', rowheight=int(val))
                elif key in ('background', 'fieldbackground', 'foreground'):
                    style.configure('Treeview', **{key: val})
    except Exception as e:
        print(f"[ERROR] CSS: {e}")

# --------------------------------------------------------------
# 6. ROW TAGS
# --------------------------------------------------------------
def decide_row_tags(pct: float, extra):
    tags = []
    if abs(pct) >= THRESH_L:
        tags.append('loss_large' if pct < 0 else 'profit_large')
    elif abs(pct) >= THRESH_N:
        tags.append('loss_normal' if pct < 0 else 'profit_normal')
    if extra in ("Profit", "Done"):
        tags.append('done')
    elif extra in ("N/A", "Error"):
        tags.append('na')
    return tuple(tags)

# --------------------------------------------------------------
# 7. BUILD UI
# --------------------------------------------------------------
def build_portfolio_ui(parent):
    # === INFO BAR ===
    info_frame = tk.Frame(parent, bg="#f0f0f0", relief="flat", bd=1)
    info_frame.pack(fill="x", padx=15, pady=(10, 5))

    info_labels = {
        "equity":       tk.Label(info_frame, text="Equity: --", font=("Segoe UI", 10, "bold"), bg="#f0f0f0"),
        "cash":         tk.Label(info_frame, text="Cash: --", font=("Segoe UI", 10), bg="#f0f0f0"),
        "settled":      tk.Label(info_frame, text="Settled: --", font=("Segoe UI", 10), bg="#f0f0f0"),
        "buying_power": tk.Label(info_frame, text="Buying Power: --", font=("Segoe UI", 10), bg="#f0f0f0"),
        "positions":    tk.Label(info_frame, text="Positions: 0", font=("Segoe UI", 10), bg="#f0f0f0"),
        "total_pnl":    tk.Label(info_frame, text="Total P&L: --", font=("Segoe UI", 10, "bold"), bg="#f0f0f0"),
    }
    for label in info_labels.values():
        label.pack(side="left", padx=12)

    # === COPY SUMMARY BUTTON ===
    copy_summary_btn = tk.Button(info_frame, text="Copy Summary", bg="#2196F3", fg="white", font=("Segoe UI", 9))
    copy_summary_btn.pack(side="right", padx=15)

    # === CONTROL BAR ===
    top = tk.Frame(parent)
    top.pack(pady=(0, 10), fill="x")
    status = tk.Label(top, text="Not connected", fg="red", font=("Segoe UI", 10, "bold"))
    status.pack(side="left", padx=15)

    input_frame = tk.Frame(top)
    input_frame.pack(side="left", padx=20)
    tk.Label(input_frame, text="Recover % Loss:", font=("Segoe UI", 9)).pack(side="left")
    pct_entry = tk.Entry(input_frame, width=8, font=("Segoe UI", 9))
    pct_entry.insert(0, "0")
    pct_entry.pack(side="left", padx=5)
    update_btn = tk.Button(input_frame, text="Update", bg="#FF9800", fg="white", width=10)
    update_btn.pack(side="left", padx=5)

    btns = tk.Frame(top)
    btns.pack(side="right", padx=10)
    refresh_btn = tk.Button(btns, text="Refresh", bg="#4CAF50", fg="white", width=10)
    refresh_btn.pack(side="left", padx=5)
    export_btn = tk.Button(btns, text="Export", bg="#2196F3", fg="white", width=10)
    export_btn.pack(side="left", padx=5)

    # === TABLE ===
    tbl = tk.Frame(parent)
    tbl.pack(fill="both", expand=True, padx=15, pady=(0,15))

    cols = ("Symbol","Shares","Avg Cost","Market Price","Market Value",
            "Unrealized P&L","Unrealized P&L %","Avg-Down Shares","Cost",
            "Buy Shares","Buy Price","New Avg Price")
    tree = ttk.Treeview(tbl, columns=cols, show="headings")
    widths = [100,80,100,110,130,130,130,110,110,100,100,130]
    for c,w in zip(cols,widths):
        tree.heading(c, text=c)
        tree.column(c, width=w, anchor="center")
    tree.pack(side="left", fill="both", expand=True)
    vsb = ttk.Scrollbar(tbl, command=tree.yview)
    vsb.pack(side="right", fill="y")
    tree.configure(yscrollcommand=vsb.set)

    apply_css(tree)

    # Tags
    tree.tag_configure('even', background=C_EVEN)
    tree.tag_configure('odd', background=C_ODD)
    tree.tag_configure('loss_normal', background=C_LOSS_N)
    tree.tag_configure('loss_large', background=C_LOSS_L)
    tree.tag_configure('profit_normal', background=C_PROFIT_N)
    tree.tag_configure('profit_large', background=C_PROFIT_L)
    tree.tag_configure('done', foreground='#757575')
    tree.tag_configure('na', foreground='#9e9e9e')

    # Storage
    buy_shares_entries = {}
    buy_price_entries  = {}
    new_avg_labels     = {}
    pos_df = pd.DataFrame()
    summ_df = pd.DataFrame()
    net_liquid = cash_value = buying_power = settled_cash = 0.0

    # === COPY ROW (Right-click) ===
    def copy_row(event):
        selected = tree.selection()
        if not selected:
            return
        iid = selected[0]
        values = tree.item(iid, "values")
        row_text = "\t".join(str(v) for v in values)
        parent.clipboard_clear()
        parent.clipboard_append(row_text)
        status.config(text="Row copied!", fg="green")
        parent.after(1500, lambda: status.config(text="Loaded", fg="green"))

    tree.bind("<Button-3>", copy_row)

    # === COPY SUMMARY ===
    def copy_summary():
        summary_text = " | ".join([
            info_labels["equity"].cget("text"),
            info_labels["cash"].cget("text"),
            info_labels["settled"].cget("text"),
            info_labels["buying_power"].cget("text"),
            info_labels["positions"].cget("text"),
            info_labels["total_pnl"].cget("text")
        ])
        parent.clipboard_clear()
        parent.clipboard_append(summary_text)
        status.config(text="Summary copied!", fg="green")
        parent.after(1500, lambda: status.config(text="Loaded", fg="green"))

    copy_summary_btn.config(command=copy_summary)

    # === HELPERS ===
    def calc_new_avg(shares, avg_cost, buy_shares, buy_price):
        if buy_shares <= 0 or buy_price <= 0: return ""
        return f"${(shares * avg_cost + buy_shares * buy_price) / (shares + buy_shares):.4f}"

    def on_buy_change(event, iid):
        try:
            bs = int(buy_shares_entries[iid].get() or 0)
            bp = float(buy_price_entries[iid].get() or 0)
        except: bs = bp = 0
        row = pos_df.iloc[tree.index(iid)]
        new_avg_labels[iid].config(text=calc_new_avg(row["Shares"], row["Avg Cost"], bs, bp))

    def place_widgets():
        for iid in tree.get_children():
            if iid not in buy_shares_entries: continue
            for col, widget in [
                ("Buy Shares", buy_shares_entries[iid]),
                ("Buy Price", buy_price_entries[iid]),
                ("New Avg Price", new_avg_labels[iid])
            ]:
                bbox = tree.bbox(iid, col)
                if bbox:
                    x, y, w, h = bbox
                    widget.place(x=x, y=y, width=w, height=h)
                    widget.lift()

    def apply_banding():
        for i, iid in enumerate(tree.get_children()):
            tags = set(tree.item(iid, "tags"))
            tags.discard('even'); tags.discard('odd')
            if not any(t in tags for t in ('loss_normal','loss_large','profit_normal','profit_large')):
                tags.add('even' if i % 2 == 0 else 'odd')
            tree.item(iid, tags=tuple(tags))

    def update_info_bar():
        if pos_df.empty:
            for label in info_labels.values():
                label.config(text="")
            info_labels["positions"].config(text="Positions: 0")
            return

        total_pnl = pos_df["Unrealized P&L"].sum()
        total_cost_basis = pos_df["Market Value"].sum() - total_pnl
        total_pct = (total_pnl / total_cost_basis * 100) if total_cost_basis != 0 else 0

        info_labels["equity"].config(text=f"Equity: ${net_liquid:,.2f}")
        info_labels["cash"].config(text=f"Cash: ${cash_value:,.2f}")
        info_labels["settled"].config(text=f"Settled: ${settled_cash:,.2f}")
        info_labels["buying_power"].config(text=f"Buying Power: ${buying_power:,.2f}")
        info_labels["positions"].config(text=f"Positions: {len(pos_df)}")
        color = "green" if total_pnl >= 0 else "red"
        info_labels["total_pnl"].config(
            text=f"Total P&L: {total_pnl:+,.2f} ({total_pct:+.2f}%)",
            fg=color
        )

    def update_avg_down():
        try: pct = float(pct_entry.get() or 0)
        except: pct = 0.0
        if pos_df.empty: 
            status.config(text="No positions", fg="red")
            return

        total_shares = total_cost = 0
        for i, idx in enumerate(pos_df.index):
            row = pos_df.loc[idx]
            extra, cost = calc_avg_down(row["Shares"], row["Avg Cost"], row["Market Price"], pct)
            pos_df.at[idx, "Avg-Down Shares"] = extra if isinstance(extra, int) else 0
            pos_df.at[idx, "Cost"] = cost
            iid = tree.get_children()[i]
            tags = decide_row_tags(row["Unrealized P&L %"], extra)
            tree.item(iid, values=(
                row["Symbol"], row["Shares"],
                f"${row['Avg Cost']:.4f}",
                f"${row['Market Price']:.4f}",
                f"${row['Market Value']:,.2f}",
                f"${row['Unrealized P&L']:,.2f}",
                f"{row['Unrealized P&L %']:+.2f}%",
                extra, cost,
                buy_shares_entries[iid].get(),
                buy_price_entries[iid].get(),
                new_avg_labels[iid].cget("text")
            ), tags=tags)
            if isinstance(extra, int):
                total_shares += extra
                if cost != "N/A":
                    total_cost += float(cost.replace('$', '').replace(',', ''))
        status.config(text=f"Updated: {pct}% → {total_shares} shares | ${total_cost:,.2f}" if total_shares else "No avg-down needed", fg="green" if total_shares else "orange")
        apply_banding()
        update_info_bar()
        parent.after(50, place_widgets)

    def refresh():
        nonlocal pos_df, summ_df, net_liquid, cash_value, buying_power, settled_cash
        status.config(text="Loading...", fg="orange")
        parent.update_idletasks()

        pos_df, summ_df, net_liquid, cash_value, buying_power, settled_cash = fetch_portfolio()

        for iid in tree.get_children(): tree.delete(iid)
        buy_shares_entries.clear()
        buy_price_entries.clear()
        new_avg_labels.clear()

        if pos_df.empty:
            status.config(text="No positions", fg="gray")
            update_info_bar()
            return

        status.config(text="Loaded", fg="green")
        for _, row in pos_df.iterrows():
            tags = decide_row_tags(row["Unrealized P&L %"], 0)
            iid = tree.insert("", "end", values=(
                row["Symbol"], row["Shares"],
                f"${row['Avg Cost']:.4f}",
                f"${row['Market Price']:.4f}",
                f"${row['Market Value']:,.2f}",
                f"${row['Unrealized P&L']:,.2f}",
                f"{row['Unrealized P&L %']:+.2f}%",
                0, "N/A", "", f"${row['Market Price']:.4f}", ""
            ), tags=tags)

            e1 = tk.Entry(tree, width=10, justify='center', font=("Segoe UI", 9))
            e1.insert(0, "0")
            e1.bind("<KeyRelease>", lambda e, i=iid: on_buy_change(e, i))
            buy_shares_entries[iid] = e1

            e2 = tk.Entry(tree, width=10, justify='center', font=("Segoe UI", 9))
            e2.insert(0, f"{row['Market Price']:.4f}")
            e2.bind("<KeyRelease>", lambda e, i=iid: on_buy_change(e, i))
            buy_price_entries[iid] = e2

            lbl = tk.Label(tree, text="", font=("Segoe UI", 9, "bold"), bg="#f9f9f9")
            new_avg_labels[iid] = lbl

        tree.pos_df = pos_df.copy()
        tree.summ_df = summ_df
        apply_banding()
        update_avg_down()
        parent.after(50, place_widgets)

    # === BINDINGS ===
    refresh_btn.config(command=refresh)
    export_btn.config(command=lambda: export_portfolio(tree.pos_df, tree.summ_df))
    update_btn.config(command=update_avg_down)
    pct_entry.bind("<Return>", lambda e: update_avg_down())
    tree.bind("<Configure>", lambda e: parent.after(50, place_widgets))
    tree.bind("<MouseWheel>", lambda e: parent.after(50, place_widgets))
    vsb.bind("<ButtonRelease-1>", lambda e: parent.after(50, place_widgets))

    parent.after(200, refresh)
    return parent

# --------------------------------------------------------------
# 8. TAB WRAPPER
# --------------------------------------------------------------
def create_portfolio_tab(parent):
    frame = ttk.Frame(parent)
    build_portfolio_ui(frame)
    return frame

# --------------------------------------------------------------
# 9. STANDALONE RUN
# --------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.title("IBKR Portfolio (Cash Account)")
    root.geometry("1700x780")
    build_portfolio_ui(root)
    root.mainloop()