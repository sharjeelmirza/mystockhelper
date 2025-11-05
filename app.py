# app.py
# Clean Dashboard – Uses create_portfolio_tab()
import tkinter as tk
from tkinter import ttk

# Import the tab wrapper
from components.portfolio_tab import create_portfolio_tab
from components.calculator_tab import create_trading_calc_tab

# --------------------------------------------------------------
# 2. READER TAB
# --------------------------------------------------------------
def create_reader_tab(parent):
    frame = ttk.Frame(parent, padding=20)
    ttk.Label(frame, text="Stock Reader – Coming Soon", font=("Segoe UI", 14, "bold")).pack(pady=50)
    ttk.Label(frame, text="This tab will contain stock data reading functionality.", font=("Segoe UI", 10)).pack(pady=10)
    return frame

# --------------------------------------------------------------
# 3. MAIN
# --------------------------------------------------------------
def main():
    root = tk.Tk()
    root.title("Trading Tools Dashboard")
    root.geometry("1450x720")
    root.minsize(1200, 600)

    style = ttk.Style()
    style.theme_use('clam')

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    # TAB 1: Portfolio Viewer
    portfolio_frame = create_portfolio_tab(notebook)
    notebook.add(portfolio_frame, text="Portfolio Viewer")

    # TAB 2: Calculator
    calculator_frame = create_trading_calc_tab(notebook)
    notebook.add(calculator_frame, text="Position Calculator")

    # TAB 3: Reader
    reader_frame = create_reader_tab(notebook)
    notebook.add(reader_frame, text="Stock Reader")

    root.mainloop()

if __name__ == "__main__":
    main()