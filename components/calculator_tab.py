# components/trading_calc_tab.py
# Trading Calculator Suite as a reusable tab
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

CONFIG_FILE = "trading_calc_config.json"

# ---------------- CONFIG ----------------
def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return {"default_currency": "$", "default_risk_percent": "2"}

def save_config(currency, risk_percent):
    with open(CONFIG_FILE, "w") as f:
        json.dump({"default_currency": currency, "default_risk_percent": risk_percent}, f)

# ---------------- MAIN TAB FUNCTION ----------------
def create_trading_calc_tab(parent):
    config = load_config()

    # Main frame
    tab = ttk.Frame(parent)
    tab.pack(fill="both", expand=True)

    # ---------------- TOP SETTINGS BAR ----------------
    settings_frame = tk.Frame(tab, bg="#f0f0f0", padx=10, pady=8)
    settings_frame.pack(fill="x", side="top")

    tk.Label(settings_frame, text="Currency:", bg="#f0f0f0", font=("Segoe UI", 9, "bold")).pack(side="left", padx=5)
    currency_var = tk.StringVar(value=config.get("default_currency", "$"))
    currency_combo = ttk.Combobox(settings_frame, textvariable=currency_var, values=["$", "€", "£", "¥", "QAR"], width=5, state="readonly")
    currency_combo.pack(side="left", padx=5)

    tk.Label(settings_frame, text="Default Risk %:", bg="#f0f0f0", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(20, 5))
    default_risk_var = tk.StringVar(value=config.get("default_risk_percent", "2"))
    risk_default_entry = tk.Entry(settings_frame, textvariable=default_risk_var, width=5)
    risk_default_entry.pack(side="left", padx=5)

    def save_settings():
        save_config(currency_var.get(), default_risk_var.get())
        risk_percent_entry.delete(0, tk.END)
        risk_percent_entry.insert(0, default_risk_var.get())
        messagebox.showinfo("Saved", "Settings saved successfully")

    tk.Button(settings_frame, text="Save Settings", command=save_settings, bg="#4CAF50", fg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=10)

    # ---------------- NOTEBOOK ----------------
    notebook = ttk.Notebook(tab)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    # ============ TAB 1: PROFIT/LOSS CALCULATOR ============
    profit_frame = ttk.Frame(notebook)
    notebook.add(profit_frame, text="Profit/Loss Calculator")

    profit_input_frame = tk.LabelFrame(profit_frame, text="Input Parameters", padx=20, pady=20, font=("Segoe UI", 10, "bold"))
    profit_input_frame.pack(fill="both", expand=True, padx=20, pady=10)

    tk.Label(profit_input_frame, text="Position Type:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", pady=8, padx=10)
    position_type_var = tk.StringVar(value="Long")
    ttk.Radiobutton(profit_input_frame, text="Long", variable=position_type_var, value="Long").grid(row=0, column=1, sticky="w")
    ttk.Radiobutton(profit_input_frame, text="Short", variable=position_type_var, value="Short").grid(row=0, column=2, sticky="w")

    tk.Label(profit_input_frame, text="Entry Price:", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="e", pady=8, padx=10)
    entry_profit = tk.Entry(profit_input_frame, width=20, font=("Segoe UI", 10))
    entry_profit.grid(row=1, column=1, columnspan=2, pady=8, padx=10, sticky="w")

    tk.Label(profit_input_frame, text="Exit Price:", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="e", pady=8, padx=10)
    exit_profit = tk.Entry(profit_input_frame, width=20, font=("Segoe UI", 10))
    exit_profit.grid(row=2, column=1, columnspan=2, pady=8, padx=10, sticky="w")

    tk.Label(profit_input_frame, text="Shares/Contracts:", font=("Segoe UI", 9)).grid(row=3, column=0, sticky="e", pady=8, padx=10)
    shares_profit = tk.Entry(profit_input_frame, width=20, font=("Segoe UI", 10))
    shares_profit.grid(row=3, column=1, columnspan=2, pady=8, padx=10, sticky="w")

    def calculate_profit_loss():
        try:
            entry_price = float(entry_profit.get())
            exit_price = float(exit_profit.get())
            shares = float(shares_profit.get())
            ptype = position_type_var.get()
            if ptype == "Long":
                pl = (exit_price - entry_price) * shares
            else:
                pl = (entry_price - exit_price) * shares
            pl_pct = ((exit_price - entry_price) / entry_price * 100) if ptype == "Long" else ((entry_price - exit_price) / entry_price * 100)
            result = f"P/L: {currency_var.get()}{pl:,.2f}\nP/L %: {pl_pct:,.2f}%\nType: {'Profit' if pl > 0 else 'Loss' if pl < 0 else 'Breakeven'}"
            profit_result.config(text=result, fg="green" if pl > 0 else "red" if pl < 0 else "black")
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numbers")

    tk.Button(profit_input_frame, text="Calculate P/L", command=calculate_profit_loss, bg="#2196F3", fg="white", font=("Segoe UI", 10, "bold"), width=20, height=2).grid(row=4, column=0, columnspan=3, pady=20)
    profit_result = tk.Label(profit_frame, text="", font=("Segoe UI", 12, "bold"), justify="left", bg="#f9f9f9", relief="solid", bd=1, padx=20, pady=20)
    profit_result.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ============ TAB 2: POSITION SIZE CALCULATOR ============
    position_frame = ttk.Frame(notebook)
    notebook.add(position_frame, text="Position Size Calculator")

    position_input_frame = tk.LabelFrame(position_frame, text="Input Parameters", padx=20, pady=20, font=("Segoe UI", 10, "bold"))
    position_input_frame.pack(fill="both", expand=True, padx=20, pady=10)

    tk.Label(position_input_frame, text="Account Size:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", pady=8, padx=10)
    account_size_entry = tk.Entry(position_input_frame, width=20, font=("Segoe UI", 10))
    account_size_entry.grid(row=0, column=1, pady=8, padx=10, sticky="w")

    tk.Label(position_input_frame, text="Risk % per Trade:", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="e", pady=8, padx=10)
    risk_percent_entry = tk.Entry(position_input_frame, width=20, font=("Segoe UI", 10))
    risk_percent_entry.insert(0, config.get("default_risk_percent", "2"))
    risk_percent_entry.grid(row=1, column=1, pady=8, padx=10, sticky="w")

    tk.Label(position_input_frame, text="Entry Price:", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="e", pady=8, padx=10)
    entry_position = tk.Entry(position_input_frame, width=20, font=("Segoe UI", 10))
    entry_position.grid(row=2, column=1, pady=8, padx=10, sticky="w")

    tk.Label(position_input_frame, text="Stop Loss Price:", font=("Segoe UI", 9)).grid(row=3, column=0, sticky="e", pady=8, padx=10)
    sl_position = tk.Entry(position_input_frame, width=20, font=("Segoe UI", 10))
    sl_position.grid(row=3, column=1, pady=8, padx=10, sticky="w")

    def calculate_position_size():
        try:
            account = float(account_size_entry.get())
            risk_pct = float(risk_percent_entry.get())
            entry = float(entry_position.get())
            sl = float(sl_position.get())
            risk_amt = account * (risk_pct / 100)
            risk_per_share = abs(entry - sl)
            if risk_per_share == 0:
                messagebox.showerror("Error", "Stop loss cannot equal entry price")
                return
            size = risk_amt / risk_per_share
            value = size * entry
            result = (f"Position Size: {size:,.2f} shares\n"
                      f"Position Value: {currency_var.get()}{value:,.2f}\n"
                      f"Risk Amount: {currency_var.get()}{risk_amt:,.2f}\n"
                      f"Risk per Share: {currency_var.get()}{risk_per_share:.2f}")
            position_result.config(text=result)
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numbers")

    tk.Button(position_input_frame, text="Calculate Position Size", command=calculate_position_size, bg="#2196F3", fg="white", font=("Segoe UI", 10, "bold"), width=20, height=2).grid(row=4, column=0, columnspan=2, pady=20)
    position_result = tk.Label(position_frame, text="", font=("Segoe UI", 12, "bold"), justify="left", bg="#f9f9f9", relief="solid", bd=1, padx=20, pady=20)
    position_result.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ============ TAB 3: SL/TP CALCULATOR ============
    sltp_frame = ttk.Frame(notebook)
    notebook.add(sltp_frame, text="SL/TP Calculator")

    sltp_input_frame = tk.LabelFrame(sltp_frame, text="Input Parameters", padx=20, pady=20, font=("Segoe UI", 10, "bold"))
    sltp_input_frame.pack(fill="both", expand=True, padx=20, pady=10)

    tk.Label(sltp_input_frame, text="Position Type:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", pady=8, padx=10)
    sltp_position_type_var = tk.StringVar(value="Long")
    ttk.Radiobutton(sltp_input_frame, text="Long", variable=sltp_position_type_var, value="Long").grid(row=0, column=1, sticky="w")
    ttk.Radiobutton(sltp_input_frame, text="Short", variable=sltp_position_type_var, value="Short").grid(row=0, column=2, sticky="w")

    tk.Label(sltp_input_frame, text="Entry Price:", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="e", pady=8, padx=10)
    entry_sltp = tk.Entry(sltp_input_frame, width=20, font=("Segoe UI", 10))
    entry_sltp.grid(row=1, column=1, columnspan=2, pady=8, padx=10, sticky="w")

    tk.Label(sltp_input_frame, text="Shares/Contracts:", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="e", pady=8, padx=10)
    shares_sltp = tk.Entry(sltp_input_frame, width=20, font=("Segoe UI", 10))
    shares_sltp.grid(row=2, column=1, columnspan=2, pady=8, padx=10, sticky="w")

    tk.Label(sltp_input_frame, text="Risk Amount:", font=("Segoe UI", 9)).grid(row=3, column=0, sticky="e", pady=8, padx=10)
    risk_sltp = tk.Entry(sltp_input_frame, width=20, font=("Segoe UI", 10))
    risk_sltp.grid(row=3, column=1, columnspan=2, pady=8, padx=10, sticky="w")

    tk.Label(sltp_input_frame, text="Risk/Reward Ratio:", font=("Segoe UI", 9)).grid(row=4, column=0, sticky="e", pady=8, padx=10)
    rr_sltp = tk.Entry(sltp_input_frame, width=20, font=("Segoe UI", 10))
    rr_sltp.insert(0, "2")
    rr_sltp.grid(row=4, column=1, columnspan=2, pady=8, padx=10, sticky="w")

    def calculate_sl_tp():
        try:
            entry = float(entry_sltp.get())
            shares = float(shares_sltp.get())
            risk = float(risk_sltp.get())
            rr = float(rr_sltp.get())
            ptype = sltp_position_type_var.get()
            risk_per_share = risk / shares
            reward = risk * rr
            if ptype == "Long":
                sl = entry - risk_per_share
                tp = entry + (risk_per_share * rr)
            else:
                sl = entry + risk_per_share
                tp = entry - (risk_per_share * rr)
            result = (f"Stop Loss: {currency_var.get()}{sl:.2f}\n"
                      f"Take Profit: {currency_var.get()}{tp:.2f}\n"
                      f"Risk: {currency_var.get()}{risk:.2f}\n"
                      f"Reward: {currency_var.get()}{reward:.2f}\n"
                      f"Risk/Reward: 1:{rr}")
            sltp_result.config(text=result)
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numbers")

    tk.Button(sltp_input_frame, text="Calculate SL/TP", command=calculate_sl_tp, bg="#2196F3", fg="white", font=("Segoe UI", 10, "bold"), width=20, height=2).grid(row=5, column=0, columnspan=3, pady=20)
    sltp_result = tk.Label(sltp_frame, text="", font=("Segoe UI", 12, "bold"), justify="left", bg="#f9f9f9", relief="solid", bd=1, padx=20, pady=20)
    sltp_result.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ============ TAB 4: AVERAGE DOWN CALCULATOR ============
    breakeven_frame = ttk.Frame(notebook)
    notebook.add(breakeven_frame, text="Average Down Calculator")

    current_position_frame = tk.LabelFrame(breakeven_frame, text="Current Position", padx=20, pady=15, font=("Segoe UI", 10, "bold"))
    current_position_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(current_position_frame, text="Initial Shares:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", pady=8, padx=10)
    initial_shares_entry = tk.Entry(current_position_frame, width=20, font=("Segoe UI", 10))
    initial_shares_entry.grid(row=0, column=1, pady=8, padx=10, sticky="w")

    tk.Label(current_position_frame, text="Entry Price:", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="e", pady=8, padx=10)
    initial_entry_price = tk.Entry(current_position_frame, width=20, font=("Segoe UI", 10))
    initial_entry_price.grid(row=1, column=1, pady=8, padx=10, sticky="w")

    tk.Label(current_position_frame, text="Current Price:", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="e", pady=8, padx=10)
    current_price_entry = tk.Entry(current_position_frame, width=20, font=("Segoe UI", 10))
    current_price_entry.grid(row=2, column=1, pady=8, padx=10, sticky="w")

    current_loss_label = tk.Label(current_position_frame, text="Current Loss: --", font=("Segoe UI", 11, "bold"), fg="red")
    current_loss_label.grid(row=3, column=0, columnspan=2, pady=10)

    def calculate_current_loss(*args):
        try:
            shares = float(initial_shares_entry.get())
            entry = float(initial_entry_price.get())
            current = float(current_price_entry.get())
            if shares <= 0 or entry <= 0 or current <= 0: return
            loss = (current - entry) * shares
            loss_pct = (loss / (entry * shares)) * 100
            if loss >= 0:
                current_loss_label.config(text=f"Current Profit: +{loss_pct:.2f}% ({currency_var.get()}{loss:,.2f})", fg="green")
            else:
                current_loss_label.config(text=f"Current Loss: {loss_pct:.2f}% ({currency_var.get()}{loss:,.2f})", fg="red")
        except: pass

    for entry in [initial_shares_entry, initial_entry_price, current_price_entry]:
        entry.bind('<KeyRelease>', calculate_current_loss)

    recovery_frame = tk.LabelFrame(breakeven_frame, text="Recovery Target", padx=20, pady=15, font=("Segoe UI", 10, "bold"))
    recovery_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(recovery_frame, text="Target Loss % (e.g., 5 for -5%):", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", pady=8, padx=10)
    target_loss_entry = tk.Entry(recovery_frame, width=20, font=("Segoe UI", 10))
    target_loss_entry.insert(0, "0")
    target_loss_entry.grid(row=0, column=1, pady=8, padx=10, sticky="w")

    def calculate_average_down():
        try:
            shares = float(initial_shares_entry.get())
            entry = float(initial_entry_price.get())
            current = float(current_price_entry.get())
            target_pct = float(target_loss_entry.get())
            if current >= entry:
                messagebox.showinfo("No Loss", "Current price is at or above entry. No averaging needed.")
                return
            init_invest = shares * entry
            target_loss = target_pct / 100
            num = shares * entry * (1 + target_loss) - shares * current
            den = current - current * (1 + target_loss)
            if abs(den) < 0.0001:
                messagebox.showerror("Error", "Cannot calculate - target equals current loss")
                return
            add_shares = num / den
            if add_shares < 0:
                messagebox.showinfo("Target Achieved", "Current loss is already better than target.")
                return
            add_cost = add_shares * current
            total_shares = shares + add_shares
            total_invest = init_invest + add_cost
            new_avg = total_invest / total_shares
            new_value = total_shares * current
            new_loss = new_value - total_invest
            new_loss_pct = (new_loss / total_invest) * 100
            gain_needed = ((new_avg - current) / current) * 100
            result = (f"CURRENT POSITION:\n"
                      f"Loss: {((current - entry)/entry*100):.2f}% ({currency_var.get()}{(current - entry)*shares:,.2f})\n"
                      f"Investment: {currency_var.get()}{init_invest:,.2f}\n\n"
                      f"TO REACH -{target_pct}% LOSS:\n"
                      f"Buy Additional: {add_shares:,.2f} shares\n"
                      f"Additional Cost: {currency_var.get()}{add_cost:,.2f}\n\n"
                      f"NEW POSITION:\n"
                      f"Total Shares: {total_shares:,.2f}\n"
                      f"New Avg Price: {currency_var.get()}{new_avg:.2f}\n"
                      f"Total Investment: {currency_var.get()}{total_invest:,.2f}\n"
                      f"New Loss: {new_loss_pct:.2f}% ({currency_var.get()}{new_loss:,.2f})\n\n"
                      f"BREAKEVEN TARGETS:\n"
                      f"Breakeven Price: {currency_var.get()}{new_avg:.2f}\n"
                      f"Gain Needed: {gain_needed:.2f}%")
            breakeven_result.config(text=result)
            if add_cost > init_invest:
                messagebox.showwarning("High Risk", "Additional investment exceeds original!")
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numbers")

    tk.Button(recovery_frame, text="Calculate Average Down", command=calculate_average_down, bg="#FF9800", fg="white", font=("Segoe UI", 10, "bold"), width=25, height=2).grid(row=1, column=0, columnspan=2, pady=15)
    breakeven_result = tk.Label(breakeven_frame, text="", font=("Segoe UI", 11, "bold"), justify="left", bg="#fff9c4", relief="solid", bd=1, padx=20, pady=20)
    breakeven_result.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ============ TAB 5: LOSS RECOVERY CALCULATOR ============
    loss_recovery_frame = ttk.Frame(notebook)
    notebook.add(loss_recovery_frame, text="Loss Recovery Calculator")

    loss_recovery_input_frame = tk.LabelFrame(loss_recovery_frame, text="Input Parameters", padx=20, pady=20, font=("Segoe UI", 10, "bold"))
    loss_recovery_input_frame.pack(fill="both", expand=True, padx=20, pady=10)

    tk.Label(loss_recovery_input_frame, text="Loss Amount:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", pady=8, padx=10)
    loss_amount_entry = tk.Entry(loss_recovery_input_frame, width=20, font=("Segoe UI", 10))
    loss_amount_entry.grid(row=0, column=1, pady=8, padx=10, sticky="w")

    tk.Label(loss_recovery_input_frame, text="Current Account Balance:", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="e", pady=8, padx=10)
    current_balance_entry = tk.Entry(loss_recovery_input_frame, width=20, font=("Segoe UI", 10))
    current_balance_entry.grid(row=1, column=1, pady=8, padx=10, sticky="w")

    tk.Label(loss_recovery_input_frame, text="Win Rate (%):", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="e", pady=8, padx=10)
    win_rate_entry = tk.Entry(loss_recovery_input_frame, width=20, font=("Segoe UI", 10))
    win_rate_entry.insert(0, "50")
    win_rate_entry.grid(row=2, column=1, pady=8, padx=10, sticky="w")

    tk.Label(loss_recovery_input_frame, text="Average Win ($):", font=("Segoe UI", 9)).grid(row=3, column=0, sticky="e", pady=8, padx=10)
    avg_win_entry = tk.Entry(loss_recovery_input_frame, width=20, font=("Segoe UI", 10))
    avg_win_entry.grid(row=3, column=1, pady=8, padx=10, sticky="w")

    tk.Label(loss_recovery_input_frame, text="Average Loss ($):", font=("Segoe UI", 9)).grid(row=4, column=0, sticky="e", pady=8, padx=10)
    avg_loss_entry = tk.Entry(loss_recovery_input_frame, width=20, font=("Segoe UI", 10))
    avg_loss_entry.grid(row=4, column=1, pady=8, padx=10, sticky="w")

    def calculate_loss_recovery():
        try:
            loss = float(loss_amount_entry.get())
            balance = float(current_balance_entry.get())
            win_rate = float(win_rate_entry.get())
            avg_win = float(avg_win_entry.get())
            avg_loss = float(avg_loss_entry.get())
            if not 0 < win_rate < 100:
                messagebox.showerror("Error", "Win rate must be 0–100")
                return
            loss_pct = (loss / (balance + loss)) * 100
            recovery_pct = (loss / balance) * 100
            wr = win_rate / 100
            expectancy = (wr * avg_win) - ((1 - wr) * avg_loss)
            trades = loss / expectancy if expectancy > 0 else float('inf')
            wins_needed = loss / avg_win if avg_win > 0 else float('inf')
            result = (f"Loss Percentage: {loss_pct:.2f}%\n"
                      f"Recovery % Needed: {recovery_pct:.2f}%\n"
                      f"Expectancy per Trade: {currency_var.get()}{expectancy:.2f}\n\n")
            if expectancy > 0:
                result += f"Trades to Recover: {trades:.1f} trades\n(at current stats)\n\n"
            else:
                result += "Negative Expectancy!\nCannot recover\n\n"
            result += f"Consecutive Wins Needed: {wins_needed:.1f}\n"
            result += f"Probability: {(wr ** wins_needed * 100):.4f}%"
            loss_recovery_result.config(text=result)
            if recovery_pct > 50:
                messagebox.showwarning("High Recovery", f"Recovering {recovery_pct:.1f}% is very hard.")
        except ValueError:
            messagebox.showerror("Input Error", "Invalid numbers")
        except ZeroDivisionError:
            messagebox.showerror("Error", "Balance cannot be zero")

    tk.Button(loss_recovery_input_frame, text="Calculate Recovery Plan", command=calculate_loss_recovery, bg="#FF5722", fg="white", font=("Segoe UI", 10, "bold"), width=20, height=2).grid(row=5, column=0, columnspan=2, pady=20)
    loss_recovery_result = tk.Label(loss_recovery_frame, text="", font=("Segoe UI", 11, "bold"), justify="left", bg="#fff3e0", relief="solid", bd=1, padx=20, pady=20)
    loss_recovery_result.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    return tab

# ---------------- STANDALONE TEST ----------------
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Trading Calculator Suite")
    root.geometry("900x700")
    create_trading_calc_tab(root)
    root.mainloop()