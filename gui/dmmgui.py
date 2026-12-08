import tkinter as tk
from tkinter import ttk

class DMMPanel(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text=" Multimeter (DMM) ", padding=15)
        
        self.mode_var = tk.StringVar(value="VOLT:DC")
        self.value_var = tk.StringVar(value="0.0000")

        ttk.Label(self, text="Active Mode:", font=("Helvetica", 10)).grid(row=0, column=0, sticky="w", pady=5)
        ttk.Label(self, textvariable=self.mode_var, font=("Helvetica", 14, "bold"), foreground="#555555").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Label(self, text="Reading:", font=("Helvetica", 10)).grid(row=2, column=0, sticky="w", pady=5)
        ttk.Label(self, textvariable=self.value_var, font=("Courier", 28, "bold"), foreground="#008800").grid(row=3, column=0, sticky="w", pady=10)

    def update_from_dict(self, state):
        self.mode_var.set(state.get('mode', "VOLT:DC"))
        val = state.get('value', 0.0)
        
        if val == float('inf'):
            self.value_var.set("OL")
        else:
            self.value_var.set(f"{val:.4f}")