# portfolio_viewer.py
# IBKR Portfolio + Live Avg-Down + Row Coloring + DEBUG + External CSS
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import asyncio
import os

# --------------------------------------------------------------
# 1. EVENT-LOOP FIX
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
# 2. FETCH PORTFOLIO – LAST CLOSE
# --------------------------------------------------------------
def fetch_portfolio():
    print("[DEBUG] fetch_portfolio() called")
    host = "127.0.0.1"
    port = 7497
    client = 1

    ib = IB()
    try:
        print(f"[DEBUG] Connecting to IBKR: {host}:{port}")
        ib.connect(host, port, clientId=client, timeout=15)
        raw = ib.positions()
        print(f"[DEBUG] Fetched {len(raw)} positions")
        if not raw:
            ib.disconnect()
            return pd.DataFrame(), pd.DataFrame()

        rows = []
        for pos in raw:
            qty = pos.position
            if qty == 0:
                continue

            contract = pos.contract
            ib.qualifyContracts(contract)
            bars = ib.reqHistoricalData(
                contract, '', '2 D', '1 day', 'TRADES', True, 1
            )
            last_close = bars[-1].close if bars else 0.0
            market_val = last_close * qty
            unrealized = (last_close - pos.avgCost) * qty
            cost_basis = pos.avgCost * qty
            unrealized_pct = (unrealized / cost_basis * 100) if cost_basis != 0 else 0.0

            rows.append({
                "Symbol": pos.contract.symbol,
                "Shares": int(qty),
                "Avg Cost": pos.avgCost,
                "Market Price": last_close,
                "Market Value": market_val,
                "Unrealized P&L": unrealized,
                "Unrealized P&L %": unrealized_pct,
                "Avg-Down Shares": 0,
                "Cost": "N/A"
            })

        pos_df = pd.DataFrame(rows)
        if pos_df.empty:
            pos_df = pd.DataFrame(columns=[
                "Symbol", "Shares", "Avg Cost", "Market Price", "Market Value",
                "Unrealized P&L", "Unrealized P&L %", "Avg-Down Shares", "Cost"
            ])

        summ = ib.accountSummary()
        summ_df = pd.DataFrame(summ)
        summ_df = summ_df[summ_df['tag'].isin(['NetLiquidation', 'TotalCashValue'])]

        ib.disconnect()
        print("[DEBUG] fetch_portfolio() SUCCESS")
        return pos_df, summ_df

    except Exception as e:
        print(f"[ERROR] fetch_portfolio() FAILED: {e}")
        messagebox.showerror("IBKR Error", f"Failed: {e}")
        if ib.isConnected():
            ib.disconnect()
        return pd.DataFrame(), pd.DataFrame()

# --------------------------------------------------------------
# 3. CALCULATE AVG-DOWN (100% CORRECT)
# --------------------------------------------------------------
def calc_avg_down(shares, avg_cost, market_price, recover_pct):
    print(f"[DEBUG] calc_avg_down({shares}, {avg_cost:.4f}, {market_price:.4f}, {recover_pct})")
    try:
        if recover_pct <= 0 or market_price <= 0:
            print("[DEBUG] → Invalid input → N/A")
            return "N/A", "N/A"

        target_avg = avg_cost * (1 - recover_pct / 100.0)
        print(f"[DEBUG] → target_avg = {target_avg:.4f}")

        # 1. In profit → no avg-down
        if market_price >= avg_cost:
            print("[DEBUG] → In profit → no action")
            return "Profit", "N/A"

        # 2. Already at or above target → no need to buy
        if market_price >= target_avg:
            print("[DEBUG] → Target met or exceeded → Done")
            return "Done", "N/A"

        # 3. Losing and below target → BUY!
        numerator = shares * (avg_cost - target_avg)
        denominator = target_avg - market_price
        print(f"[DEBUG] → num={numerator:.2f}, den={denominator:.2f}")

        if denominator == 0:
            return "N/A", "N/A"

        extra = numerator / denominator
        extra = max(0, int(extra + 0.5))
        cost = extra * market_price
        print(f"[DEBUG] → extra={extra}, cost=${cost:,.2f}")
        return extra, f"${cost:,.2f}"

    except Exception as e:
        print(f"[ERROR] calc_avg_down: {e}")
        return "Error", "N/A"

# --------------------------------------------------------------
# 4. EXPORT
# --------------------------------------------------------------
def export_portfolio(pos_df, summ_df):
    print("[DEBUG] export_portfolio() called")
    if pos_df.empty:
        messagebox.showwarning("No Data", "Nothing to export.")
        return
    f = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
    if not f:
        return
    try:
        with pd.ExcelWriter(f, engine='openpyxl') as writer:
            pos_df.to_excel(writer, sheet_name="Positions", index=False)
            if not summ_df.empty:
                summ_df.to_excel(writer, sheet_name="Summary", index=False)
        messagebox.showinfo("Done", f"Saved:\n{f}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# --------------------------------------------------------------
# 5. APPLY EXTERNAL CSS
# --------------------------------------------------------------
def apply_css():
    print("[DEBUG] apply_css() called")
    style = ttk.Style()
    css_file = "style.css"
    if not os.path.exists(css_file):
        print(f"[WARN] {css_file} not found. Using default style.")
        return

    try:
        with open(css_file, "r") as f:
            css = f.read()
        print(f"[DEBUG] CSS loaded:\n{css}")

        for line in css.splitlines():
            line = line.strip()
            if not line or line.startswith('#') or ':' not in line:
                continue
            key, val = line.split(':', 1)
            key = key.strip()
            val = val.strip().strip(';')
            if key == 'background':
                style.configure('Treeview', background=val)
            elif key == 'foreground':
                style.configure('Treeview', foreground=val)
            elif key == 'fieldbackground':
                style.configure('Treeview', fieldbackground=val)
            elif key == 'rowheight':
                style.configure('Treeview', rowheight=int(val))
            elif key.startswith('tag_even_'):
                style.map('Treeview', background=[('even', val)])
            elif key.startswith('tag_odd_'):
                style.map('Treeview', background=[('odd', val)])
        print("[DEBUG] CSS applied.")
    except Exception as e:
        print(f"[ERROR] CSS parse failed: {e}")

# --------------------------------------------------------------
# 6. GUI + ROW COLORING + DEBUG
# --------------------------------------------------------------
def main():
    print("[DEBUG] main() started")
    root = tk.Tk()
    root.title("IBKR Portfolio + Live Avg-Down + Row Coloring")
    root.geometry("1450x720")

    apply_css()

    # === TOP BAR ===
    top = tk.Frame(root)
    top.pack(pady=12, fill="x")
    status = tk.Label(top, text="Not connected", fg="red", font=("Segoe UI", 10, "bold"))
    status.grid(row=0, column=0, padx=15)
    equity = tk.Label(top, text="Equity: --", font=("Segoe UI", 10))
    equity.grid(row=0, column=1, padx=15)
    cash = tk.Label(top, text="Cash: --", font=("Segoe UI", 10))
    cash.grid(row=0, column=2, padx=15)

    # === INPUT + UPDATE ===
    input_frame = tk.Frame(top)
    input_frame.grid(row=0, column=3, padx=20)
    tk.Label(input_frame, text="Recover % Loss:", font=("Segoe UI", 9)).pack(side="left")
    pct_entry = tk.Entry(input_frame, width=8, font=("Segoe UI", 9))
    pct_entry.insert(0, "0")
    pct_entry.pack(side="left", padx=5)
    update_btn = tk.Button(input_frame, text="Update", bg="#FF9800", fg="white", width=10)
    update_btn.pack(side="left", padx=5)

    # === REFRESH / EXPORT ===
    btns = tk.Frame(top)
    btns.grid(row=0, column=4, padx=10)
    refresh_btn = tk.Button(btns, text="Refresh", bg="#4CAF50", fg="white", width=10)
    refresh_btn.pack(side="left", padx=5)
    export_btn = tk.Button(btns, text="Export", bg="#2196F3", fg="white", width=10)
    export_btn.pack(side="left", padx=5)

    # === TABLE ===
    tbl = tk.Frame(root)
    tbl.pack(fill="both", expand=True, padx=15, pady=(0,15))
    cols = ("Symbol", "Shares", "Avg Cost", "Market Price", "Market Value", 
            "Unrealized P&L", "Unrealized P&L %", "Avg-Down Shares", "Cost")
    tree = ttk.Treeview(tbl, columns=cols, show="headings", style="Treeview")
    
    widths = [100, 80, 100, 110, 130, 130, 130, 120, 130]
    for c, w in zip(cols, widths):
        tree.heading(c, text=c)
        tree.column(c, width=w, anchor="center")

    tree.pack(side="left", fill="both", expand=True)
    vsb = ttk.Scrollbar(tbl, command=tree.yview)
    vsb.pack(side="right", fill="y")
    tree.configure(yscrollcommand=vsb.set)

    # === ROW TAGS & COLORS ===
    tree.tag_configure('even', background='#e6f3ff')
    tree.tag_configure('odd', background='#ffffff')
    tree.tag_configure('loss', background='#ffebee')      # Light red
    tree.tag_configure('profit', background='#e8f5e9')    # Light green
    tree.tag_configure('done', foreground='#757575')      # Gray text
    tree.tag_configure('na', foreground='#9e9e9e')        # Lighter gray

    pos_df = pd.DataFrame()
    summ_df = pd.DataFrame()

    def apply_banding():
        print("[DEBUG] apply_banding()")
        for i, item in enumerate(tree.get_children()):
            current_tags = tree.item(item, "tags")
            base_tag = 'even' if i % 2 == 0 else 'odd'
            new_tags = [base_tag]
            if 'loss' in current_tags:
                new_tags.append('loss')
            if 'profit' in current_tags:
                new_tags.append('profit')
            if 'done' in current_tags:
                new_tags.append('done')
            if 'na' in current_tags:
                new_tags.append('na')
            tree.item(item, tags=tuple(new_tags))

    def update_avg_down():
        print("\n[DEBUG] UPDATE BUTTON PRESSED")
        try:
            pct = float(pct_entry.get() or 0)
            print(f"[DEBUG] pct = {pct}")
        except:
            print("[ERROR] Invalid input")
            pct = 0.0

        if pos_df.empty:
            print("[DEBUG] No data")
            status.config(text="No positions", fg="red")
            return

        total_shares = 0
        total_cost = 0.0
        action_count = 0

        for i, idx in enumerate(pos_df.index):
            row = pos_df.loc[idx]
            extra, cost = calc_avg_down(row["Shares"], row["Avg Cost"], row["Market Price"], pct)

            pos_df.at[idx, "Avg-Down Shares"] = extra
            pos_df.at[idx, "Cost"] = cost

            iid = tree.get_children()[i]

            # === DETERMINE TAGS ===
            tags = []
            if row["Unrealized P&L %"] < 0:
                tags.append('loss')
            elif row["Unrealized P&L %"] > 0:
                tags.append('profit')

            if extra == "Profit":
                tags.append('done')
            elif extra == "Done":
                tags.append('done')
            elif extra in ("N/A", "Error"):
                tags.append('na')

            tree.item(iid, values=(
                row["Symbol"], row["Shares"],
                f"${row['Avg Cost']:.4f}",
                f"${row['Market Price']:.4f}",
                f"${row['Market Value']:,.2f}",
                f"${row['Unrealized P&L']:,.2f}",
                f"{row['Unrealized P&L %']:+.2f}%",
                extra,
                cost
            ), tags=tuple(tags))

            if isinstance(extra, int):
                total_shares += extra
                if cost != "N/A":
                    total_cost += float(cost.replace('$', '').replace(',', ''))
                action_count += 1

        if action_count > 0:
            status.config(text=f"Updated: {pct}% → {total_shares} shares | ${total_cost:,.2f}", fg="green")
        elif pct > 0:
            status.config(text=f"No avg-down needed (all in profit or target met)", fg="orange")
        else:
            status.config(text="Enter % > 0", fg="gray")

        apply_banding()
        print(f"[DEBUG] UPDATE COMPLETE")

    def refresh():
        print("\n[DEBUG] REFRESH BUTTON PRESSED")
        nonlocal pos_df, summ_df
        status.config(text="Loading...", fg="orange")
        root.update_idletasks()
        pos_df, summ_df = fetch_portfolio()

        for i in tree.get_children():
            tree.delete(i)

        if pos_df.empty:
            status.config(text="No positions", fg="gray")
            return

        status.config(text="Loaded (Last Close)", fg="green")
        try:
            net = summ_df[summ_df['tag'] == 'NetLiquidation']['value'].iloc[0]
            csh = summ_df[summ_df['tag'] == 'TotalCashValue']['value'].iloc[0]
            equity.config(text=f"Equity: ${net:,.2f}")
            cash.config(text=f"Cash: ${csh:,.2f}")
        except Exception as e:
            print(f"[ERROR] Summary parse: {e}")

        for idx, row in pos_df.iterrows():
            tags = []
            if row["Unrealized P&L %"] < 0:
                tags.append('loss')
            elif row["Unrealized P&L %"] > 0:
                tags.append('profit')

            tree.insert("", "end", values=(
                row["Symbol"], row["Shares"],
                f"${row['Avg Cost']:.4f}",
                f"${row['Market Price']:.4f}",
                f"${row['Market Value']:,.2f}",
                f"${row['Unrealized P&L']:,.2f}",
                f"{row['Unrealized P&L %']:+.2f}%",
                0, "N/A"
            ), tags=tuple(tags))

        tree.pos_df = pos_df
        tree.summ_df = summ_df
        apply_banding()
        update_avg_down()
        print("[DEBUG] REFRESH COMPLETE")

    # Bindings
    refresh_btn.config(command=refresh)
    export_btn.config(command=lambda: export_portfolio(tree.pos_df, tree.summ_df))
    update_btn.config(command=update_avg_down)
    pct_entry.bind("<Return>", lambda e: update_avg_down())

    print("[DEBUG] GUI ready. Starting auto-refresh...")
    root.after(200, refresh)
    root.mainloop()

if __name__ == "__main__":
    main()