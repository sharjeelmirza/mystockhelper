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

config = load_config()

# ---------------- CALCULATION FUNCTIONS ----------------
def calculate_profit_loss():
    try:
        entry_price = float(entry_profit.get())
        exit_price = float(exit_profit.get())
        shares = float(shares_profit.get())
        position_type = position_type_var.get()
        
        if position_type == "Long":
            profit_loss = (exit_price - entry_price) * shares
        else:  # Short
            profit_loss = (entry_price - exit_price) * shares
        
        profit_loss_pct = ((exit_price - entry_price) / entry_price * 100) if position_type == "Long" else ((entry_price - exit_price) / entry_price * 100)
        
        result_text = f"P/L: {currency_var.get()}{profit_loss:,.2f}\n"
        result_text += f"P/L %: {profit_loss_pct:,.2f}%\n"
        result_text += f"Type: {'Profit' if profit_loss > 0 else 'Loss' if profit_loss < 0 else 'Breakeven'}"
        
        profit_result.config(text=result_text, fg="green" if profit_loss > 0 else "red" if profit_loss < 0 else "black")
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numbers")

def calculate_position_size():
    try:
        account_size = float(account_size_entry.get())
        risk_percent = float(risk_percent_entry.get())
        entry_price = float(entry_position.get())
        stop_loss = float(sl_position.get())
        
        risk_amount = account_size * (risk_percent / 100)
        risk_per_share = abs(entry_price - stop_loss)
        
        if risk_per_share == 0:
            messagebox.showerror("Error", "Stop loss cannot equal entry price")
            return
        
        position_size = risk_amount / risk_per_share
        position_value = position_size * entry_price
        
        result_text = f"Position Size: {position_size:,.2f} shares\n"
        result_text += f"Position Value: {currency_var.get()}{position_value:,.2f}\n"
        result_text += f"Risk Amount: {currency_var.get()}{risk_amount:,.2f}\n"
        result_text += f"Risk per Share: {currency_var.get()}{risk_per_share:.2f}"
        
        position_result.config(text=result_text)
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numbers")

def calculate_sl_tp():
    try:
        entry_price = float(entry_sltp.get())
        shares = float(shares_sltp.get())
        risk_amount = float(risk_sltp.get())
        reward_ratio = float(rr_sltp.get())
        position_type = sltp_position_type_var.get()
        
        risk_per_share = risk_amount / shares
        reward_amount = risk_amount * reward_ratio
        
        if position_type == "Long":
            stop_loss = entry_price - risk_per_share
            take_profit = entry_price + (risk_per_share * reward_ratio)
        else:  # Short
            stop_loss = entry_price + risk_per_share
            take_profit = entry_price - (risk_per_share * reward_ratio)
        
        result_text = f"Stop Loss: {currency_var.get()}{stop_loss:.2f}\n"
        result_text += f"Take Profit: {currency_var.get()}{take_profit:.2f}\n"
        result_text += f"Risk: {currency_var.get()}{risk_amount:.2f}\n"
        result_text += f"Reward: {currency_var.get()}{reward_amount:.2f}\n"
        result_text += f"Risk/Reward: 1:{reward_ratio}"
        
        sltp_result.config(text=result_text)
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numbers")

def calculate_breakeven():
    try:
        entry_price = float(entry_breakeven.get())
        shares = float(shares_breakeven.get())
        commission = float(commission_breakeven.get())
        position_type = breakeven_position_type_var.get()
        
        total_commission = commission * 2  # Entry + Exit
        commission_per_share = total_commission / shares
        
        if position_type == "Long":
            breakeven_price = entry_price + commission_per_share
        else:  # Short
            breakeven_price = entry_price - commission_per_share
        
        result_text = f"Breakeven Price: {currency_var.get()}{breakeven_price:.2f}\n"
        result_text += f"Total Commission: {currency_var.get()}{total_commission:.2f}\n"
        result_text += f"Commission per Share: {currency_var.get()}{commission_per_share:.4f}"
        
        breakeven_result.config(text=result_text)
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numbers")

def calculate_current_loss():
    """Calculate and display current loss percentage in real-time"""
    try:
        shares = float(initial_shares_entry.get())
        entry = float(initial_entry_price.get())
        current = float(current_price_entry.get())
        
        if shares <= 0 or entry <= 0 or current <= 0:
            return
        
        current_value = shares * current
        initial_investment = shares * entry
        loss_amount = current_value - initial_investment
        loss_percent = (loss_amount / initial_investment) * 100
        
        if loss_percent >= 0:
            current_loss_label.config(
                text=f"Current Profit: +{loss_percent:.2f}% ({currency_var.get()}{loss_amount:,.2f})",
                fg="green"
            )
        else:
            current_loss_label.config(
                text=f"Current Loss: {loss_percent:.2f}% ({currency_var.get()}{loss_amount:,.2f})",
                fg="red"
            )
    except ValueError:
        current_loss_label.config(text="Current Loss: --", fg="black")

def calculate_average_down():
    """Calculate how many shares needed to reach target loss percentage"""
    try:
        initial_shares = float(initial_shares_entry.get())
        entry_price = float(initial_entry_price.get())
        current_price = float(current_price_entry.get())
        target_loss_percent = float(target_loss_entry.get())
        
        if initial_shares <= 0 or entry_price <= 0 or current_price <= 0:
            messagebox.showerror("Error", "All values must be positive")
            return
        
        if current_price >= entry_price:
            messagebox.showinfo("No Loss", "Current price is at or above entry price. No averaging down needed.")
            return
        
        # Current position
        initial_investment = initial_shares * entry_price
        current_value = initial_shares * current_price
        current_loss = current_value - initial_investment
        current_loss_percent = (current_loss / initial_investment) * 100
        
        # Target calculations
        target_loss_decimal = target_loss_percent / 100
        
        # Formula: (initial_shares * entry_price + new_shares * current_price) * (1 + target_loss_decimal) = 
        #          (initial_shares + new_shares) * current_price
        # Solving for new_shares:
        numerator = initial_shares * entry_price * (1 + target_loss_decimal) - initial_shares * current_price
        denominator = current_price - current_price * (1 + target_loss_decimal)
        
        if abs(denominator) < 0.0001:
            messagebox.showerror("Error", "Cannot calculate - target loss equals current loss percentage")
            return
        
        additional_shares = numerator / denominator
        
        if additional_shares < 0:
            messagebox.showinfo("Target Achieved", 
                f"Your current loss of {current_loss_percent:.2f}% is already better than your target of -{target_loss_percent}%")
            return
        
        # Calculate results
        additional_investment = additional_shares * current_price
        total_shares = initial_shares + additional_shares
        total_investment = initial_investment + additional_investment
        new_avg_price = total_investment / total_shares
        new_total_value = total_shares * current_price
        new_loss = new_total_value - total_investment
        new_loss_percent = (new_loss / total_investment) * 100
        
        # Price needed to breakeven after averaging down
        breakeven_price = new_avg_price
        
        # Price needed to recover original investment
        original_breakeven = total_investment / total_shares
        
        result_text = f"📊 CURRENT POSITION:\n"
        result_text += f"Loss: {current_loss_percent:.2f}% ({currency_var.get()}{current_loss:,.2f})\n"
        result_text += f"Investment: {currency_var.get()}{initial_investment:,.2f}\n\n"
        
        result_text += f"🎯 TO REACH -{target_loss_percent}% LOSS:\n"
        result_text += f"Buy Additional: {additional_shares:,.2f} shares\n"
        result_text += f"Additional Cost: {currency_var.get()}{additional_investment:,.2f}\n\n"
        
        result_text += f"📈 NEW POSITION:\n"
        result_text += f"Total Shares: {total_shares:,.2f}\n"
        result_text += f"New Avg Price: {currency_var.get()}{new_avg_price:.2f}\n"
        result_text += f"Total Investment: {currency_var.get()}{total_investment:,.2f}\n"
        result_text += f"New Loss: {new_loss_percent:.2f}% ({currency_var.get()}{new_loss:,.2f})\n\n"
        
        result_text += f"💰 BREAKEVEN TARGETS:\n"
        result_text += f"Breakeven Price: {currency_var.get()}{breakeven_price:.2f}\n"
        result_text += f"(Price needs to reach {currency_var.get()}{breakeven_price:.2f} to break even)\n"
        result_text += f"Gain Needed: {((breakeven_price - current_price) / current_price * 100):.2f}%"
        
        breakeven_result.config(text=result_text)
        
        # Warning for large additional investments
        if additional_investment > initial_investment:
            messagebox.showwarning("Large Investment", 
                f"⚠ Additional investment ({currency_var.get()}{additional_investment:,.2f}) exceeds original investment!\n\n"
                f"This significantly increases your risk. Consider if this aligns with your risk management plan.")
        
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numbers")
    except Exception as e:
        messagebox.showerror("Calculation Error", f"An error occurred: {str(e)}")

def calculate_loss_recovery():
    try:
        loss_amount = float(loss_amount_entry.get())
        current_balance = float(current_balance_entry.get())
        win_rate = float(win_rate_entry.get())
        avg_win = float(avg_win_entry.get())
        avg_loss = float(avg_loss_entry.get())
        
        if win_rate <= 0 or win_rate >= 100:
            messagebox.showerror("Error", "Win rate must be between 0 and 100")
            return
        
        # Calculate loss percentage
        loss_percent = (loss_amount / (current_balance + loss_amount)) * 100
        recovery_percent_needed = (loss_amount / current_balance) * 100
        
        # Calculate expectancy
        win_rate_decimal = win_rate / 100
        loss_rate_decimal = 1 - win_rate_decimal
        expectancy = (win_rate_decimal * avg_win) - (loss_rate_decimal * avg_loss)
        
        # Calculate trades needed to recover
        if expectancy > 0:
            trades_needed = loss_amount / expectancy
        else:
            trades_needed = float('inf')
        
        # Calculate consecutive wins needed
        if avg_win > 0:
            consecutive_wins = loss_amount / avg_win
        else:
            consecutive_wins = float('inf')
        
        result_text = f"Loss Percentage: {loss_percent:.2f}%\n"
        result_text += f"Recovery % Needed: {recovery_percent_needed:.2f}%\n"
        result_text += f"Expectancy per Trade: {currency_var.get()}{expectancy:.2f}\n\n"
        
        if expectancy > 0:
            result_text += f"Trades to Recover: {trades_needed:.1f} trades\n"
            result_text += f"(at current win rate & avg P/L)\n\n"
        else:
            result_text += f"⚠ Negative Expectancy!\n"
            result_text += f"Cannot recover with current stats\n\n"
        
        result_text += f"Consecutive Wins Needed: {consecutive_wins:.1f}\n"
        result_text += f"Probability: {(win_rate_decimal ** consecutive_wins * 100):.4f}%"
        
        loss_recovery_result.config(text=result_text)
        
        # Visual warning if recovery is difficult
        if recovery_percent_needed > 50:
            messagebox.showwarning("High Recovery Required", 
                f"Recovering {recovery_percent_needed:.1f}% is extremely difficult.\n"
                f"Consider reducing position sizes and focusing on high-probability setups.")
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numbers")
    except ZeroDivisionError:
        messagebox.showerror("Error", "Current balance cannot be zero")

# ---------------- GUI SETUP ----------------
root = tk.Tk()
root.title("Trading Calculator Suite")
root.geometry("900x700")
root.resizable(True, True)

# Style
style = ttk.Style()
style.theme_use('clam')

# Top settings bar
settings_frame = tk.Frame(root, bg="#f0f0f0", padx=10, pady=8)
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

# Notebook for tabs
notebook = ttk.Notebook(root)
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

tk.Button(sltp_input_frame, text="Calculate SL/TP", command=calculate_sl_tp, bg="#2196F3", fg="white", font=("Segoe UI", 10, "bold"), width=20, height=2).grid(row=5, column=0, columnspan=3, pady=20)

sltp_result = tk.Label(sltp_frame, text="", font=("Segoe UI", 12, "bold"), justify="left", bg="#f9f9f9", relief="solid", bd=1, padx=20, pady=20)
sltp_result.pack(fill="both", expand=True, padx=20, pady=(0, 20))

# ============ TAB 4: AVERAGE DOWN CALCULATOR ============
breakeven_frame = ttk.Frame(notebook)
notebook.add(breakeven_frame, text="Average Down Calculator")

# Top section - Current Position
current_position_frame = tk.LabelFrame(breakeven_frame, text="Current Position", padx=20, pady=15, font=("Segoe UI", 10, "bold"))
current_position_frame.pack(fill="x", padx=20, pady=10)

tk.Label(current_position_frame, text="Initial Shares:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", pady=8, padx=10)
initial_shares_entry = tk.Entry(current_position_frame, width=20, font=("Segoe UI", 10))
initial_shares_entry.grid(row=0, column=1, pady=8, padx=10, sticky="w")
initial_shares_entry.bind('<KeyRelease>', lambda e: calculate_current_loss())

tk.Label(current_position_frame, text="Entry Price:", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="e", pady=8, padx=10)
initial_entry_price = tk.Entry(current_position_frame, width=20, font=("Segoe UI", 10))
initial_entry_price.grid(row=1, column=1, pady=8, padx=10, sticky="w")
initial_entry_price.bind('<KeyRelease>', lambda e: calculate_current_loss())

tk.Label(current_position_frame, text="Current Price:", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="e", pady=8, padx=10)
current_price_entry = tk.Entry(current_position_frame, width=20, font=("Segoe UI", 10))
current_price_entry.grid(row=2, column=1, pady=8, padx=10, sticky="w")
current_price_entry.bind('<KeyRelease>', lambda e: calculate_current_loss())

# Current loss display
current_loss_label = tk.Label(current_position_frame, text="Current Loss: --", font=("Segoe UI", 11, "bold"), fg="red")
current_loss_label.grid(row=3, column=0, columnspan=2, pady=10)

# Bottom section - Recovery Target
recovery_frame = tk.LabelFrame(breakeven_frame, text="Recovery Target", padx=20, pady=15, font=("Segoe UI", 10, "bold"))
recovery_frame.pack(fill="x", padx=20, pady=10)

tk.Label(recovery_frame, text="Target Loss % (e.g., 5 for -5%):", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", pady=8, padx=10)
target_loss_entry = tk.Entry(recovery_frame, width=20, font=("Segoe UI", 10))
target_loss_entry.insert(0, "0")
target_loss_entry.grid(row=0, column=1, pady=8, padx=10, sticky="w")

tk.Button(recovery_frame, text="Calculate Average Down", command=calculate_average_down, bg="#FF9800", fg="white", font=("Segoe UI", 10, "bold"), width=25, height=2).grid(row=1, column=0, columnspan=2, pady=15)

# Result display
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

tk.Button(loss_recovery_input_frame, text="Calculate Recovery Plan", command=calculate_loss_recovery, bg="#FF5722", fg="white", font=("Segoe UI", 10, "bold"), width=20, height=2).grid(row=5, column=0, columnspan=2, pady=20)

loss_recovery_result = tk.Label(loss_recovery_frame, text="", font=("Segoe UI", 11, "bold"), justify="left", bg="#fff3e0", relief="solid", bd=1, padx=20, pady=20)
loss_recovery_result.pack(fill="both", expand=True, padx=20, pady=(0, 20))

root.mainloop()