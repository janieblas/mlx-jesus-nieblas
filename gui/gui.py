import tkinter as tk
from tkinter import ttk
import json
import os
from gui.psgui import PSPanel
from gui.dmmgui import DMMPanel
from gui.circuitgui import CircuitPanel

class TestStationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Test Station - Graphic Pilot")
        self.root.geometry("900x750")
        self.root.configure(padx=20, pady=20)

        self.style = ttk.Style()
        self.style.theme_use('clam') 

        self.r_var = tk.StringVar(value="150")
        self.led_status_var = tk.StringVar(value="bueno")

        self._build_ui()
        self._load_config()
        self._auto_refresh() 

    def _build_ui(self):
        self.ps_panel = PSPanel(self.root)
        self.ps_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.dmm_panel = DMMPanel(self.root)
        self.dmm_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        self.circuit_panel = CircuitPanel(self.root)
        self.circuit_panel.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)

        frame_dut = ttk.LabelFrame(self.root, text=" Configuración del DUT (Circuito) ", padding=10)
        frame_dut.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        ttk.Label(frame_dut, text="Resistencia (Ω):").pack(side="left", padx=5)
        entry_r = ttk.Entry(frame_dut, textvariable=self.r_var, width=10)
        entry_r.pack(side="left", padx=5)
        entry_r.bind("<Return>", lambda e: self._save_config())
        entry_r.bind("<FocusOut>", lambda e: self._save_config())

        ttk.Label(frame_dut, text="Estado del LED:").pack(side="left", padx=15)
        
        btn_led_ok = ttk.Button(frame_dut, text="LED Bueno", command=lambda: self._set_led("bueno"))
        btn_led_ok.pack(side="left", padx=5)
        
        btn_led_bad = ttk.Button(frame_dut, text="LED Quemado", command=lambda: self._set_led("quemado"))
        btn_led_bad.pack(side="left", padx=5)

        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

    def _save_config(self):
        try:
            r_val = float(self.r_var.get())
        except ValueError:
            r_val = 150.0
            
        config = {
            "resistencia": r_val,
            "led_estado": self.led_status_var.get()
        }
        os.makedirs("sim/mem", exist_ok=True)
        with open("sim/mem/dut_config.json", "w") as f:
            json.dump(config, f)

    def _set_led(self, status):
        self.led_status_var.set(status)
        self._save_config()

    def _load_config(self):
        if os.path.exists("sim/mem/dut_config.json"):
            try:
                with open("sim/mem/dut_config.json", "r") as f:
                    config = json.load(f)
                    self.r_var.set(str(config.get("resistencia", 150.0)))
                    self.led_status_var.set(config.get("led_estado", "bueno"))
            except Exception:
                pass

    def _auto_refresh(self):
        ps_state = self._read_json("sim/mem/ps_state.json", {"voltage": 0.0, "output": False})
        self.ps_panel.update_from_dict(ps_state)

        os.makedirs("sim/mem", exist_ok=True)
        dut_input = {
            "voltage": ps_state.get("voltage", 0.0),
            "output": ps_state.get("output", False)
        }
        try:
            with open("sim/mem/dut_input.json", "w") as f:
                json.dump(dut_input, f)
        except Exception:
            pass

        physics = self._read_json("sim/mem/dmm_state.json", {
            "n1": 0.0, "n2": 0.0, "v_res": 0.0, "v_led": 0.0, "current": 0.0, "led_estado": "bueno"
        })
        mode_state = self._read_json("sim/mem/dmm_mode.json", {"mode": "VOLT:DC"})
        
        modo_actual = mode_state.get("mode", "VOLT:DC")
        v_measured = physics.get("n1", 0.0) - physics.get("n2", 0.0)
        
        if modo_actual == "VOLT:DC":
            valor_dmm = v_measured
        elif modo_actual == "CURR:DC":
            valor_dmm = physics.get("current", 0.0)
        elif modo_actual == "RES":
            if physics.get("led_estado", "bueno") == "quemado":
                valor_dmm = float('inf')
            else:
                valor_dmm = 500.0
        else:
            valor_dmm = 0.0
            
        self.dmm_panel.update_from_dict({"mode": modo_actual, "value": valor_dmm})

        is_on = ps_state.get("output", False) and ps_state.get("voltage", 0.0) > 0

        self.circuit_panel.update_measurements(
            v_res=physics.get("v_res", 0.0),
            i_circuit=physics.get("current", 0.0),
            v_led=physics.get("v_led", 0.0),
            v_measured=v_measured,
            is_on=is_on,
            led_status=self.led_status_var.get()
        )

        self.root.after(500, self._auto_refresh)

    def _read_json(self, filename, default):
        if os.path.exists(filename):
            try:
                with open(filename, "r") as f:
                    return json.load(f)
            except Exception:
                return default
        return default

if __name__ == "__main__":
    root = tk.Tk()
    app = TestStationGUI(root)
    root.mainloop()