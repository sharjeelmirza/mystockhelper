# launcher.py
# Central launcher — opens your existing apps
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
from pathlib import Path

# List of your apps
APPS = [
    {"title": "Position Calculator", "file": "calculator.py"},
    {"title": "Read Stock Data",     "file": "readStockData.py"},
    {"title": "Portfolio Viewer",    "file": "portfolio_viewer.py"}
    
]

def run_app(script_path):
    if not Path(script_path).exists():
        messagebox.showerror("Error", f"File not found:\n{script_path}")
        return
    subprocess.Popen([sys.executable, script_path])

# GUI
root = tk.Tk()
root.title("Trading Tools")
root.geometry("380x220")
root.resizable(False, False)

ttk.Label(root, text="Select Tool", font=("Segoe UI", 14, "bold")).pack(pady=20)

for app in APPS:
    btn = ttk.Button(
        root,
        text=app["title"],
        width=30,
        command=lambda p=app["file"]: run_app(p)
    )
    btn.pack(pady=6)

ttk.Label(root, text="Add new tools in APPS list", font=("Segoe UI", 8)).pack(pady=15)

root.mainloop()