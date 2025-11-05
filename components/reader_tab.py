# pip install pandas requests openpyxl pytz yfinance ib_insync
import asyncio
try:
    loop = asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests, pandas as pd, yfinance as yf, json, os
from datetime import datetime
import pytz
from ib_insync import IB, Stock, util

CONFIG_FILE = "config.json"
current_df = None

# ---------------- CONFIG ----------------
def load_config():
    print("[DEBUG] Loading config...")
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            data = json.load(f)
            print(f"[DEBUG] Config loaded: {data}")
            return {
                "interval": data.get("interval", "60min"),
                "timezone": data.get("timezone", "New York"),
                "stocks": data.get("stocks", []),
                "lookback": data.get("lookback", "7"),
                "av_api": data.get("av_api", ""),
                "ib_host": data.get("ib_host", "127.0.0.1"),
                "ib_port": data.get("ib_port", 7497),
                "ib_client": data.get("ib_client", 1)
            }
    else:
        print("[DEBUG] No config found. Creating default.")
        save_config("60min", "New York", [], "7", "", "127.0.0.1", 7497, 1)
        return {"interval": "60min", "timezone": "New York", "stocks": [], "lookback": "7",
                "av_api": "", "ib_host": "127.0.0.1", "ib_port": 7497, "ib_client": 1}

def save_config(interval, timezone, stocks, lookback, av_api, ib_host, ib_port, ib_client):
    print(f"[DEBUG] Saving config: interval={interval}, tz={timezone}, stocks={stocks}")
    with open(CONFIG_FILE, "w") as f:
        json.dump({
            "interval": interval, "timezone": timezone, "stocks": stocks,
            "lookback": lookback, "av_api": av_api,
            "ib_host": ib_host, "ib_port": ib_port, "ib_client": ib_client
        }, f, indent=4)

config = load_config()

# ---------------- TIMEZONE ----------------
def convert_timezone(ts, tz_name):
    if pd.isna(ts):
        return pd.NaT
    if ts.tzinfo is not None:
        ts = ts.tz_convert('UTC').tz_localize(None)
    ts = pytz.utc.localize(ts)
    target = {"New York": "America/New_York", "Qatar": "Asia/Qatar"}.get(tz_name, "UTC")
    return ts.astimezone(pytz.timezone(target))

def is_extended(ts):
    if pd.isna(ts):
        return False
    ny = pytz.timezone("America/New_York")
    try:
        ts_ny = ts.astimezone(ny) if ts.tzinfo else ny.localize(ts)
        market_open = ts_ny.replace(hour=9, minute=30, second=0, microsecond=0)
        market_close = ts_ny.replace(hour=16, minute=0, second=0, microsecond=0)
        return ts_ny < market_open or ts_ny > market_close
    except:
        return False

# ---------------- FETCH HELPERS ----------------
def fix_timestamp(df):
    print(f"[DEBUG] fix_timestamp: before -> {df.columns.tolist()} | row0: {df.iloc[0].to_dict() if not df.empty else 'EMPTY'}")
    rename_map = {
        'Datetime': 'timestamp', 'DateTime': 'timestamp',
        'Open': 'open', 'High': 'high', 'Low': 'low', 'Close': 'close', 'Volume': 'volume',
        'date': 'timestamp', 'open': 'open', 'high': 'high', 'low': 'low', 'close': 'close', 'volume': 'volume',
        'average': 'average', 'barCount': 'barCount'
    }
    df = df.rename(columns=lambda x: x.strip())
    df = df.rename(columns=rename_map)
    required = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns after rename: {missing}")
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    df["timestamp"] = df["timestamp"].dt.tz_convert('UTC').dt.tz_localize(None)
    df = df.dropna(subset=["timestamp"]).copy()
    keep_cols = required + [c for c in df.columns if c not in required]
    df = df[keep_cols]
    print(f"[DEBUG] fix_timestamp: after -> {df.columns.tolist()} | rows: {len(df)}")
    return df

# ---------------- FETCH FUNCTIONS ----------------
def fetch_alpha_vantage(symbol, interval, lookback_days, api_key):
    print(f"[DEBUG] Fetching Alpha Vantage: {symbol} | {interval} | {lookback_days}d")
    url = f"https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol={symbol}&interval={interval}&apikey={api_key}&datatype=csv"
    df = pd.read_csv(url)
    print(f"[DEBUG] AV raw rows: {len(df)}")
    if df.empty or "timestamp" not in df.columns:
        raise ValueError("Alpha Vantage returned no data or unexpected CSV.")
    df.rename(columns=lambda x: x.strip().lower(), inplace=True)
    df = fix_timestamp(df)
    cutoff = df["timestamp"].max() - pd.Timedelta(days=lookback_days)
    df = df[df["timestamp"] >= cutoff]
    print(f"[DEBUG] AV filtered rows: {len(df)} | from {df['timestamp'].min()} to {df['timestamp'].max()}")
    return df

def fetch_yahoo(symbol, interval, lookback_days):
    print(f"[DEBUG] Fetching Yahoo Finance: {symbol} | {interval} | {lookback_days}d")
    map_interval = {"1min":"1m","5min":"5m","15min":"15m","30min":"30m","60min":"60m"}
    yf_interval = map_interval.get(interval, "60m")
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=f"{lookback_days}d", interval=yf_interval, actions=False)
    print(f"[DEBUG] YF raw rows: {len(df)}")
    if df.empty:
        raise ValueError("Yahoo Finance returned no data.")
    df = df.reset_index().rename(columns={
        "Datetime":"timestamp","Open":"open","High":"high","Low":"low","Close":"close","Volume":"volume"
    })
    df = fix_timestamp(df)
    print(f"[DEBUG] YF final rows: {len(df)} | from {df['timestamp'].min()} to {df['timestamp'].max()}")
    return df

def fetch_ibkr(symbol, interval, lookback_days, host, port, client, extended_hours=True):
    print(f"[DEBUG] Fetching IBKR: {symbol} | {interval} | {lookback_days}d | host={host}:{port}")
    ib = IB()
    ib.connect(host, port, clientId=client)
    contract = Stock(symbol, "SMART", "USD")
    ib.qualifyContracts(contract)
    bars = ib.reqHistoricalData(
        contract,
        endDateTime='',
        durationStr=f'{lookback_days} D',
        barSizeSetting={"1min":"1 min","5min":"5 mins","15min":"15 mins",
                        "30min":"30 mins","60min":"1 hour"}.get(interval,"1 hour"),
        whatToShow='TRADES',
        useRTH=not extended_hours,
        formatDate=1
    )
    if not bars:
        ib.disconnect()
        raise ValueError("IBKR returned no data.")
    df = util.df(bars).rename(columns={"date":"timestamp"})
    ib.disconnect()
    df = fix_timestamp(df)
    print(f"[DEBUG] IBKR rows: {len(df)} | from {df['timestamp'].min()} to {df['timestamp'].max()}")
    return df

# ---------------- VOLUME FORMATTING ----------------
def format_volume(vol):
    if pd.isna(vol) or vol == 0:
        return ""
    if vol >= 1_000_000_000:
        return f"{vol/1_000_000_000:.2f}B"
    elif vol >= 1_000_000:
        return f"{vol/1_000_000:.2f}M"
    elif vol >= 1_000:
        return f"{vol/1_000:.2f}K"
    else:
        return f"{int(vol)}"

# ---------------- TOP TREEVIEW ----------------
def populate_top_tree(df, timezone):
    print(f"[DEBUG] populate_top_tree: {len(df)} rows, timezone={timezone}")
    top_tree.delete(*top_tree.get_children())
    if df.empty:
        return

    df["date"] = df["timestamp"].dt.date

    # Precompute daily high/low
    daily_agg = df.groupby("date").agg(
        day_high=("high", "max"),
        day_low=("low", "min")
    )

    for day in sorted(df["date"].unique(), reverse=True):
        day_df = df[df["date"] == day].sort_values("timestamp", ascending=False)
        if day_df.empty:
            continue

        o = day_df.iloc[-1]["open"]
        h = day_df["high"].max()
        l = day_df["low"].min()
        c = day_df.iloc[0]["close"]
        v = int(day_df["volume"].sum())

        pid = top_tree.insert("", tk.END,
                text=f"{day} | O:{o:.2f} H:{h:.2f} L:{l:.2f} C:{c:.2f} V:{format_volume(v)}",
                open=True, tags=("day_header",))

        day_high = daily_agg.loc[day, "day_high"]
        day_low  = daily_agg.loc[day, "day_low"]
        tol = 1e-6

        for _, r in day_df.iterrows():
            ts = convert_timezone(r["timestamp"], timezone)
            if pd.isna(ts):
                continue

            tags = []
            if abs(r["high"] - day_high) < tol:
                tags.append("bar_high")
            if abs(r["low"] - day_low) < tol:
                tags.append("bar_low")

            top_tree.insert(pid, tk.END,
                text=f"{ts.strftime('%H:%M')} | O:{r['open']:.2f} H:{r['high']:.2f} L:{r['low']:.2f} C:{r['close']:.2f} V:{format_volume(r['volume'])}",
                tags=tuple(tags))

    # Tags
    top_tree.tag_configure("day_header", background="#FFD700", font=("Segoe UI", 10, "bold"))
    top_tree.tag_configure("bar_high", background="#90EE90")
    top_tree.tag_configure("bar_low",  background="#FFB6C1")

# ---------------- BOTTOM TABLE ----------------
def populate_bottom_table_empty():
    bottom_table.delete(*bottom_table.get_children())
    for h in range(24):
        bottom_table.insert("", tk.END, values=(f"{h:02d}:00", "", "", 0, 0))

def update_hourly_analysis_auto(df):
    global current_df
    print(f"[DEBUG] update_hourly_analysis_auto: {len(df)} rows | cols: {df.columns.tolist()}")
    if df is None or df.empty:
        populate_bottom_table_empty()
        return

    tz_name = tz_combo.get()
    interval = interval_combo.get()
    mins = {"1min":1,"5min":5,"15min":15,"30min":30,"60min":60}.get(interval,60)
    print(f"[DEBUG] Analysis: tz={tz_name}, interval={interval} ({mins} min bins)")

    df = df.copy()
    df["ts_local"] = df["timestamp"].apply(lambda x: convert_timezone(x, tz_name))
    df = df.dropna(subset=["ts_local"]).copy()
    if df.empty:
        print("[DEBUG] No valid local timestamps")
        populate_bottom_table_empty()
        return

    df["date"]   = df["ts_local"].dt.date
    df["hour"]   = df["ts_local"].dt.hour
    df["minute"] = df["ts_local"].dt.minute
    df["minutes"] = df["hour"]*60 + df["minute"]
    df["ext"]    = df["ts_local"].apply(is_extended)

    bins = list(range(0, 24*60, mins))
    df["bin"] = pd.cut(df["minutes"], bins=bins+[24*60], labels=bins, right=False)
    df["bin"] = df["bin"].astype('int64', errors='ignore')
    df = df.dropna(subset=["bin"]).copy()
    if df.empty:
        print("[DEBUG] All rows dropped after binning")
        populate_bottom_table_empty()
        return

    print(f"[DEBUG] After binning: {len(df)} rows, {df['bin'].nunique()} bins")

    daily = df.groupby("date").agg(
        day_high=("close", "max"),
        day_low=("close", "min")
    ).reset_index()
    df = df.merge(daily, on="date", how="left")
    tol = 1e-6
    df["is_day_high"] = (df["close"] - df["day_high"]).abs() < tol
    df["is_day_low"]  = (df["day_low"] - df["close"]).abs() < tol

    stats = df.groupby("bin").agg(
        avg=("close","mean"),
        avg_vol=("volume","mean"),
        high_cnt=("is_day_high","sum"),
        low_cnt=("is_day_low","sum"),
        ext=("ext","any"),
        rows=("close","count")
    ).reindex(bins)

    stats["high_cnt"] = stats["high_cnt"].fillna(0).astype('int64')
    stats["low_cnt"]  = stats["low_cnt"].fillna(0).astype('int64')
    stats["rows"]     = stats["rows"].fillna(0).astype('int64')
    stats["ext"]      = stats["ext"].fillna(False).astype(bool)
    stats["avg_vol"]  = stats["avg_vol"].fillna(0)

    real = stats[stats["rows"] > 0]
    mx = real["avg"].max() if not real.empty else None
    mn = real["avg"].min() if not real.empty else None
    max_bin = real["avg"].idxmax() if mx is not None else None
    min_bin = real["avg"].idxmin() if mn is not None else None
    print(f"[DEBUG] Real bins: {len(real)}, Avg: {mn:.2f} → {mx:.2f}")

    # === TAG STYLES ===
    bottom_table.tag_configure("extended", background="#d9d9d9")
    bottom_table.tag_configure("max_avg_row", background="#006400", foreground="white", font=("Segoe UI", 9, "bold"))
    bottom_table.tag_configure("min_avg_row", background="#FF0000", foreground="white", font=("Segoe UI", 9, "bold"))
    bottom_table.tag_configure("max_extended", background="#006400", foreground="white", font=("Segoe UI", 9, "bold"))
    bottom_table.tag_configure("min_extended", background="#FF0000", foreground="white", font=("Segoe UI", 9, "bold"))

    bottom_table.delete(*bottom_table.get_children())
    for b in bins:
        row = stats.loc[b]
        h, m = b // 60, b % 60
        lbl = f"{h:02d}:{m:02d}"
        avg_val = row['avg']
        avg_str = f"{avg_val:.2f}" if pd.notna(avg_val) else ""
        avg_vol = row['avg_vol']
        vol_str = format_volume(avg_vol) if pd.notna(avg_vol) and avg_vol > 0 else ""
        high_cnt = int(row['high_cnt'])
        low_cnt = int(row['low_cnt'])

        tag = ""
        if avg_val is not None:
            if b == max_bin:
                tag = "max_extended" if row['ext'] else "max_avg_row"
                print(f"  [DEBUG] {lbl} = {avg_val:.2f} → HIGHEST AVG")
            elif b == min_bin:
                tag = "min_extended" if row['ext'] else "min_avg_row"
                print(f"  [DEBUG] {lbl} = {avg_val:.2f} → LOWEST AVG")
            elif row['ext']:
                tag = "extended"
        elif row['ext']:
            tag = "extended"

        iid = bottom_table.insert("", "end", values=(lbl, avg_str, vol_str, high_cnt, low_cnt))
        if tag:
            bottom_table.item(iid, tags=(tag,))

# ---------------- FETCH DATA ----------------
def fetch_data():
    global current_df
    symbol = symbol_combo.get().strip().upper()
    interval = interval_combo.get()
    tz = tz_combo.get()

    lookback_val = lookback_combo.get().strip()
    try:
        lookback = int(lookback_val)
        if lookback <= 0:
            messagebox.showerror("Error", "Lookback days must be a positive number")
            return
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number for lookback days")
        return

    source = source_combo.get()
    if not symbol:
        messagebox.showerror("Error","Enter a symbol")
        return

    print(f"\n[DEBUG] === FETCH START === symbol={symbol}, source={source}, interval={interval}, lookback={lookback}d, tz={tz}")

    if symbol not in config["stocks"]:
        config["stocks"].append(symbol)
        symbol_combo['values'] = config["stocks"]

    save_config(interval, tz, config["stocks"], str(lookback),
                av_entry.get().strip(), ib_host_entry.get(),
                int(ib_port_entry.get()), int(ib_client_entry.get()))

    fetch_button.config(text="Loading...", state="disabled")
    root.update_idletasks()

    try:
        df = None
        if source == "Alpha Vantage":
            try:
                df = fetch_alpha_vantage(symbol, interval, lookback, av_entry.get().strip())
            except Exception as e:
                print(f"[DEBUG] AV failed: {e}")
                messagebox.showwarning("AV failed", f"{e}\nFalling back to Yahoo")
                df = fetch_yahoo(symbol, interval, lookback)
        elif source == "Yahoo Finance":
            df = fetch_yahoo(symbol, interval, lookback)
        elif source == "IBKR":
            df = fetch_ibkr(symbol, interval, lookback,
                            ib_host_entry.get(), int(ib_port_entry.get()),
                            int(ib_client_entry.get()), extended_hours=True)
        else:
            raise ValueError("Unknown source")

        if df is None or df.empty:
            raise ValueError("No rows returned")

        current_df = df
        print(f"[DEBUG] FINAL DATA: {len(df)} rows, columns: {list(df.columns)}")
        populate_top_tree(df, tz)
        update_hourly_analysis_auto(df)

       # Update stats panel
        total_bars = len(df)
        total_vol = df["volume"].sum()
        high_price = df["high"].max()
        low_price = df["low"].min()
        start = df["timestamp"].min().date()
        end = df["timestamp"].max().date()
        days_count = (end - start).days + 1

        # Find dates of high/low
        high_date = df.loc[df["high"].idxmax(), "timestamp"].date()
        low_date = df.loc[df["low"].idxmin(), "timestamp"].date()

        stock_name_label.config(text=symbol)
        date_range_label.config(text=f"{start} → {end}")
        days_label.config(text=f" ({days_count} days)")
        total_bars_label.config(text=f"{total_bars:,}")
        highest_price_label.config(text=f"${high_price:.2f}")
        high_date_label.config(text=f"on {high_date}")
        lowest_price_label.config(text=f"${low_price:.2f}")
        low_date_label.config(text=f"on {low_date}")
        price_range_label.config(text=f"${high_price - low_price:.2f}")
        total_volume_label.config(text=f"{format_volume(total_vol)}")
    except Exception as e:
        print(f"[DEBUG] FETCH FAILED: {e}")
        messagebox.showerror("Error", f"Failed to fetch data:\n{e}")
    finally:
        fetch_button.config(text="Fetch Data", state="normal")

# ---------------- EXPORT ----------------
def export_excel():
    global current_df
    if current_df is None or current_df.empty:
        messagebox.showwarning("No Data", "Fetch data first")
        return

    f = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")])
    if not f:
        return

    try:
        out = current_df.copy()
        for c in out.columns:
            if pd.api.types.is_datetime64_any_dtype(out[c]):
                out[c] = out[c].apply(lambda x: x.replace(tzinfo=None) if hasattr(x, 'tzinfo') and x.tzinfo else x)

        bottom_data = []
        for iid in bottom_table.get_children():
            vals = bottom_table.item(iid, "values")
            bottom_data.append(vals)

        bottom_df = pd.DataFrame(bottom_data, columns=[
            "Time", "Average Close", "Average Volume", "High Count", "Low Count"
        ])

        with pd.ExcelWriter(f, engine='openpyxl') as writer:
            out.to_excel(writer, sheet_name="Raw Data", index=False)
            bottom_df.to_excel(writer, sheet_name="Hourly Analysis", index=False)

        print(f"[DEBUG] Exported raw: {len(out)} rows | analysis: {len(bottom_df)} rows")
        messagebox.showinfo("Done", f"Saved:\n{f}\n\nSheets: Raw Data, Hourly Analysis")

    except Exception as e:
        messagebox.showerror("Failed", f"Error: {e}")
# ---------------- GUI ----------------
root = tk.Tk()
root.title("Stock Dashboard – Tree + Hourly Analysis")
root.geometry("1200x720")

top = tk.Frame(root, padx=10, pady=10)
top.pack(fill="x")

left_frame = tk.LabelFrame(top, text="Controls", padx=10, pady=10)
left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

tk.Label(left_frame, text="Symbol:").grid(row=0, column=0, sticky="e", pady=3)
symbol_combo = ttk.Combobox(left_frame, values=config["stocks"], width=12)
if config["stocks"]: symbol_combo.set(config["stocks"][-1])
symbol_combo.grid(row=0, column=1, padx=4, pady=3)

tk.Label(left_frame, text="Source:").grid(row=0, column=2, sticky="e", pady=3)
source_combo = ttk.Combobox(left_frame, values=["Alpha Vantage","Yahoo Finance","IBKR"], width=14, state="readonly")
source_combo.set("Alpha Vantage")
source_combo.grid(row=0, column=3, padx=4, pady=3)

tk.Label(left_frame, text="API Key (AV):").grid(row=0, column=4, sticky="e", pady=3)
av_entry = tk.Entry(left_frame, width=22)
av_entry.insert(0, config.get("av_api",""))
av_entry.grid(row=0, column=5, padx=4, pady=3)

tk.Label(left_frame, text="Interval:").grid(row=1, column=0, sticky="e", pady=3)
interval_combo = ttk.Combobox(left_frame, values=["1min","5min","15min","30min","60min"], width=12, state="readonly")
interval_combo.set(config["interval"])
interval_combo.grid(row=1, column=1, padx=4, pady=3)

tk.Label(left_frame, text="Timezone:").grid(row=1, column=2, sticky="e", pady=3)
tz_combo = ttk.Combobox(left_frame, values=["UTC","New York","Qatar"], width=12, state="readonly")
tz_combo.set(config["timezone"])
tz_combo.grid(row=1, column=3, padx=4, pady=3)

tk.Label(left_frame, text="Lookback (days):").grid(row=1, column=4, sticky="e", pady=3)
lookback_combo = ttk.Combobox(left_frame, values=["7","30","90","180","365"], width=12)
lookback_combo.set(config["lookback"])
lookback_combo.grid(row=1, column=5, padx=4, pady=3)

tk.Label(left_frame, text="IB Host:").grid(row=2, column=0, sticky="e", pady=3)
ib_host_entry = tk.Entry(left_frame, width=14)
ib_host_entry.insert(0, config["ib_host"])
ib_host_entry.grid(row=2, column=1, padx=4, pady=3)

tk.Label(left_frame, text="Port:").grid(row=2, column=2, sticky="e", pady=3)
ib_port_entry = tk.Entry(left_frame, width=8)
ib_port_entry.insert(0, config["ib_port"])
ib_port_entry.grid(row=2, column=3, padx=4, pady=3)

tk.Label(left_frame, text="Client:").grid(row=2, column=4, sticky="e", pady=3)
ib_client_entry = tk.Entry(left_frame, width=8)
ib_client_entry.insert(0, config["ib_client"])
ib_client_entry.grid(row=2, column=5, padx=4, pady=3)

fetch_button = tk.Button(left_frame, text="Fetch Data", command=fetch_data, width=12)
fetch_button.grid(row=3, column=0, columnspan=2, pady=8)
tk.Button(left_frame, text="Export Excel", command=export_excel, width=12).grid(row=3, column=2, columnspan=2, pady=8)

right_frame = tk.LabelFrame(top, text="Statistics", padx=10, pady=10)
right_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

top.columnconfigure(0, weight=1)
top.columnconfigure(1, weight=1)

# Stock Name
tk.Label(right_frame, text="Stock Name:", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="e", pady=5, padx=5)
stock_name_label = tk.Label(right_frame, text="--", font=("Segoe UI", 9), fg="#333")
stock_name_label.grid(row=0, column=1, sticky="w", pady=5, padx=5)

# Date Range + Days
tk.Label(right_frame, text="Date Range:", font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="e", pady=5, padx=5)
date_range_frame = tk.Frame(right_frame)
date_range_frame.grid(row=1, column=1, sticky="w", pady=5, padx=5)
date_range_label = tk.Label(date_range_frame, text="-- → --", font=("Segoe UI", 9), fg="#333")
date_range_label.pack(side="left")
days_label = tk.Label(date_range_frame, text="", font=("Segoe UI", 8), fg="#555")
days_label.pack(side="left", padx=(5,0))

# Total Bars
tk.Label(right_frame, text="Total Bars:", font=("Segoe UI", 9, "bold")).grid(row=2, column=0, sticky="e", pady=5, padx=5)
total_bars_label = tk.Label(right_frame, text="--", font=("Segoe UI", 9), fg="#333")
total_bars_label.grid(row=2, column=1, sticky="w", pady=5, padx=5)

# Highest Price + Date
tk.Label(right_frame, text="Highest Price:", font=("Segoe UI", 9, "bold")).grid(row=3, column=0, sticky="e", pady=5, padx=5)
high_frame = tk.Frame(right_frame)
high_frame.grid(row=3, column=1, sticky="w", pady=5, padx=5)
highest_price_label = tk.Label(high_frame, text="--", font=("Segoe UI", 10, "bold"), fg="#006400")
highest_price_label.pack(side="left")
high_date_label = tk.Label(high_frame, text="", font=("Segoe UI", 8), fg="#006400")
high_date_label.pack(side="left", padx=(5,0))

# Lowest Price + Date
tk.Label(right_frame, text="Lowest Price:", font=("Segoe UI", 9, "bold")).grid(row=4, column=0, sticky="e", pady=5, padx=5)
low_frame = tk.Frame(right_frame)
low_frame.grid(row=4, column=1, sticky="w", pady=5, padx=5)
lowest_price_label = tk.Label(low_frame, text="--", font=("Segoe UI", 10, "bold"), fg="#FF0000")
lowest_price_label.pack(side="left")
low_date_label = tk.Label(low_frame, text="", font=("Segoe UI", 8), fg="#FF0000")
low_date_label.pack(side="left", padx=(5,0))

# Price Range
tk.Label(right_frame, text="Price Range:", font=("Segoe UI", 9, "bold")).grid(row=5, column=0, sticky="e", pady=5, padx=5)
price_range_label = tk.Label(right_frame, text="--", font=("Segoe UI", 9), fg="#333")
price_range_label.grid(row=5, column=1, sticky="w", pady=5, padx=5)

# Total Volume
tk.Label(right_frame, text="Total Volume:", font=("Segoe UI", 9, "bold")).grid(row=6, column=0, sticky="e", pady=5, padx=5)
total_volume_label = tk.Label(right_frame, text="--", font=("Segoe UI", 9), fg="#333")
total_volume_label.grid(row=6, column=1, sticky="w", pady=5, padx=5)

# Tree
tree_f = tk.LabelFrame(root, text="Stock Data (Tree)", padx=5, pady=5)
tree_f.pack(fill="both", expand=True, padx=10, pady=5)
top_tree = ttk.Treeview(tree_f, show="tree")
top_tree.pack(fill="both", expand=True)

# Table
tbl_f = tk.LabelFrame(root, text="Hourly Analysis Table", padx=5, pady=5)
tbl_f.pack(fill="both", expand=True, padx=10, pady=5)
cols = ("Hour","Average Close","Average Volume","High Count","Low Count")
scr = tk.Scrollbar(tbl_f, orient="vertical")
scr.pack(side="right", fill="y")
bottom_table = ttk.Treeview(tbl_f, columns=cols, show="headings", yscrollcommand=scr.set)
for c in cols:
    bottom_table.heading(c, text=c)
    bottom_table.column(c, width=120, anchor="center")
bottom_table.pack(fill="both", expand=True)
scr.config(command=bottom_table.yview)

populate_bottom_table_empty()
print("[DEBUG] GUI initialized. Ready.")
root.mainloop()