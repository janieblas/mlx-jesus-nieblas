import tkinter as tk
from tkinter import ttk

class PSPanel(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text=" Power Supply (PS) ", padding=15)
        
        self.voltage_var = tk.StringVar(value="0.00 V")
        self.current_var = tk.StringVar(value="1.000 A")
        
        ttk.Label(self, text="Voltage Setting:", font=("Helvetica", 10)).grid(row=0, column=0, sticky="w", pady=5)
        ttk.Label(self, textvariable=self.voltage_var, font=("Helvetica", 20, "bold"), foreground="#0055aa").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Label(self, text="Current Limit:", font=("Helvetica", 10)).grid(row=2, column=0, sticky="w", pady=5)
        ttk.Label(self, textvariable=self.current_var, font=("Helvetica", 20, "bold"), foreground="#aa0000").grid(row=3, column=0, sticky="w", pady=5)

    def update_from_dict(self, state):
        self.voltage_var.set(f"{state.get('voltage', 0.0):.2f} V")
        self.current_var.set(f"{state.get('current', 1.0):.3f} A")