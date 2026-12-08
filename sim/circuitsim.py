import time
import json
import os

MEM_DIR = "sim/mem"
DMM_STATE_FILE = os.path.join(MEM_DIR, "dmm_state.json")
CONFIG_FILE = os.path.join(MEM_DIR, "dut_config.json")
INPUT_FILE = os.path.join(MEM_DIR, "dut_input.json")
PS_STATE_FILE = os.path.join(MEM_DIR, "ps_state.json")

class Circuito:
    def __init__(self):
        self.r_val = 150.0
        self.led_status = "bueno"
        self.v_led_fwd = 2.0

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    config = json.load(f)
                    self.r_val = config.get("resistencia", 150.0)
                    self.led_status = config.get("led_estado", "bueno")
                    self.v_led_fwd = config.get("led_voltaje", 2.0)
            except Exception:
                pass

    def simular(self, v_source, is_on):
        self.load_config()
        
        v_led = 0.0
        v_res = 0.0
        current = 0.0

        if is_on and v_source > 0:
            if self.led_status == "quemado":
                v_led = v_source 
                v_res = 0.0
                current = 0.0
            else:
                if v_source <= self.v_led_fwd:
                    v_led = v_source
                    v_res = 0.0
                    current = 0.0
                else:
                    v_led = self.v_led_fwd
                    v_res = v_source - self.v_led_fwd
                    current = v_res / self.r_val if self.r_val > 0 else 0.0

        return {
            "n1": v_led, 
            "n2": 0.0, 
            "n3": v_source, 
            "n4": v_source,
            "v_res": v_res, 
            "current": current, 
            "v_led": v_led,
            "resistencia": self.r_val, 
            "led_estado": self.led_status
        }

def run_simulation():
    os.makedirs(MEM_DIR, exist_ok=True)
    print("[DUT] Simulador físico iniciado...")
    
    circuito = Circuito()

    while True:
        v_source = 0.0
        is_on = False
        
        if os.path.exists(PS_STATE_FILE):
            try:
                with open(PS_STATE_FILE, "r") as f:
                    ps = json.load(f)
                    v_source = ps.get("voltage", 0.0)
                    is_on = ps.get("output", False)
            except Exception:
                pass
        
        if os.path.exists(INPUT_FILE):
            try:
                with open(INPUT_FILE, "r") as f:
                    inp = json.load(f)
                    v_source = inp.get("voltage", v_source)
                    is_on = inp.get("output", is_on)
            except Exception:
                pass

        estado_dut = circuito.simular(v_source, is_on)
        
        with open(DMM_STATE_FILE, "w") as f:
            json.dump(estado_dut, f)
            
        time.sleep(0.1)

if __name__ == "__main__":
    run_simulation()