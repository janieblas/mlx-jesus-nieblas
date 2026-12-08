import tkinter as tk
from tkinter import ttk
import json
import os

class CircuitPanel(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text=" DUT: Resistor + LED Circuit ", padding=10)
        
        self.canvas = tk.Canvas(self, bg="#fcfcfc", height=250, highlightthickness=1, highlightbackground="#cccccc")
        self.canvas.pack(fill="both", expand=True)
        
        self.v_res_text = None
        self.i_text = None
        self.v_led_text = None
        self.v_measure_text = None
        self.led_polygon = None
        self.r_text = None
        self.arrows = []

        self._draw_circuit()

    def _draw_circuit(self):
        cy = 140 
        x_start = 100
        x_r_in, x_r_out = 250, 350      
        x_led_in, x_led_out = 500, 550  
        x_end = 750
        
        # Cables
        self.canvas.create_line(x_start, cy, x_r_in, cy, width=2)
        self.canvas.create_line(x_r_out, cy, x_led_in, cy, width=2)
        self.canvas.create_line(x_led_out, cy, x_end, cy, width=2)
        self.canvas.create_line(x_end, cy, x_end, cy + 100, width=2)
        self.canvas.create_line(x_start, cy + 100, x_end, cy + 100, width=2)
        self.canvas.create_line(x_start, cy + 100, x_start, cy, width=2)

        # Resistencia
        self.canvas.create_rectangle(x_r_in, cy - 15, x_r_out, cy + 15, outline="black", width=2, fill="#e0e0e0")
        self.r_text = self.canvas.create_text((x_r_in + x_r_out)/2, cy - 30, text="150 Ω", font=("Helvetica", 11, "bold"))
        self.canvas.create_text((x_r_in + x_r_out)/2, cy + 30, text="R1", font=("Helvetica", 10, "italic"))

        # LED
        self.led_polygon = self.canvas.create_polygon(x_led_in, cy - 15, x_led_in, cy + 15, x_led_out, cy, fill="#ff4444", outline="black", width=2)
        self.canvas.create_line(x_led_out, cy - 15, x_led_out, cy + 15, width=3)
        
        # Flechas de luz
        arrow1 = self.canvas.create_line(x_led_out + 10, cy - 20, x_led_out + 25, cy - 35, width=1, arrow=tk.LAST)
        arrow2 = self.canvas.create_line(x_led_out + 20, cy - 10, x_led_out + 35, cy - 25, width=1, arrow=tk.LAST)
        self.arrows = [arrow1, arrow2]
        
        self.canvas.create_text((x_led_in + x_led_out)/2, cy + 35, text="LED", font=("Helvetica", 10, "italic"))

        # Etiquetas Fuente
        self.canvas.create_text(x_start - 20, cy - 10, text="+", font=("Helvetica", 16, "bold"), fill="red")
        self.canvas.create_text(x_start - 20, cy + 100, text="-", font=("Helvetica", 16, "bold"), fill="blue")
        self.canvas.create_text(x_start - 40, cy + 50, text="PS", font=("Arial", 11, "bold"), angle=90, fill="#555555")

        # Textos de medición
        self.v_res_text = self.canvas.create_text((x_r_in + x_r_out)/2, cy - 55, text="V_R: --- V", font=("Courier", 10, "bold"), fill="#0055aa")
        self.i_text = self.canvas.create_text((x_start + x_end)/2, cy + 85, text="I: --- mA", font=("Courier", 10, "bold"), fill="#aa0000")
        self.v_led_text = self.canvas.create_text((x_led_in + x_led_out)/2, cy - 55, text="V_LED: --- V", font=("Courier", 10, "bold"), fill="#008800")
        self.v_measure_text = self.canvas.create_text((x_r_in + x_led_out)/2, cy - 80, text="V_medido: --- V", font=("Courier", 14, "bold"), fill="#0055aa")

        # --- NODOS DE VOLTAJE (N1 y N2) ---
        n1_x = x_led_in
        self.canvas.create_oval(n1_x - 5, cy - 5, n1_x + 5, cy + 5, fill="red", outline="black")
        self.canvas.create_text(n1_x, cy - 25, text="N1 (+)", font=("Arial", 10, "bold"), fill="red")

        n2_x = (x_start + x_end) / 2
        n2_y = cy + 100
        self.canvas.create_oval(n2_x - 5, n2_y - 5, n2_x + 5, n2_y + 5, fill="blue", outline="black")
        self.canvas.create_text(n2_x, n2_y + 20, text="N2 (COM)", font=("Arial", 10, "bold"), fill="blue")

        # --- NODOS DE CORRIENTE (N3 y N4) ---
        n3_x = 130 
        self.canvas.create_oval(n3_x - 5, cy - 5, n3_x + 5, cy + 5, fill="orange", outline="black")
        self.canvas.create_text(n3_x, cy - 25, text="N3 (+A)", font=("Arial", 10, "bold"), fill="orange")
        
        n4_x = n3_x + 60
        self.canvas.create_oval(n4_x - 5, cy - 5, n4_x + 5, cy + 5, fill="orange", outline="black")
        self.canvas.create_text(n4_x, cy - 25, text="N4 (-A)", font=("Arial", 10, "bold"), fill="orange")

    def update_measurements(self, v_res, i_circuit, v_led, v_measured, is_on, led_status="bueno"):
        r_val = 150.0
        if os.path.exists("sim/mem/dut_config.json"):
            try:
                with open("sim/mem/dut_config.json", "r") as f:
                    r_val = json.load(f).get("resistencia", 150.0)
            except: pass
        self.canvas.itemconfig(self.r_text, text=f"{r_val:.0f} Ω")

        if not is_on:
            self.canvas.itemconfig(self.v_res_text, text="V_R: 0.00 V")
            self.canvas.itemconfig(self.i_text, text="I: 0.00 mA")
            self.canvas.itemconfig(self.v_led_text, text="V_LED: 0.00 V")
            self.canvas.itemconfig(self.v_measure_text, text="V_medido: 0.00 V")
            self.canvas.itemconfig(self.led_polygon, fill="#aa2222")
            for arrow in self.arrows:
                self.canvas.itemconfig(arrow, fill="#fcfcfc")
        else:
            self.canvas.itemconfig(self.v_res_text, text=f"V_R: {v_res:.2f} V")
            self.canvas.itemconfig(self.i_text, text=f"I: {i_circuit*1000:.1f} mA")
            self.canvas.itemconfig(self.v_led_text, text=f"V_LED: {v_led:.2f} V")
            self.canvas.itemconfig(self.v_measure_text, text=f"V_medido: {v_measured:.2f} V")
            
            if led_status == "quemado":
                self.canvas.itemconfig(self.led_polygon, fill="#333333")
                for arrow in self.arrows:
                    self.canvas.itemconfig(arrow, fill="#fcfcfc")
            else:
                self.canvas.itemconfig(self.led_polygon, fill="#ffff00")
                for arrow in self.arrows:
                    self.canvas.itemconfig(arrow, fill="black")