import socketserver
import json
import os

INSTRUMENT_IP = '127.0.0.1'
INSTRUMENT_PORT = 5020
MEM_DIR = "sim/mem"
STATE_FILE = os.path.join(MEM_DIR, "dmm_state.json")
MODE_FILE = os.path.join(MEM_DIR, "dmm_mode.json")

class Multimeter:
    def __init__(self):
        self.idn = "SIMULADOR,DMM1000,SN0002,1.0"
        self.mode = 'VOLT:DC'
        self.errors = []
        self.state = {"n1": 0.0, "n2": 0.0, "current": 0.0, "led_estado": "bueno", "r_measured": 500.0}

    def push_error(self, code, msg):
        self.errors.append(f'{code},"{msg}"')

    def pop_error(self):
        return self.errors.pop(0) if self.errors else '0,"No error"'

    def update_json_mode(self):
        os.makedirs(MEM_DIR, exist_ok=True)
        with open(MODE_FILE, "w") as f:
            json.dump({"mode": self.mode}, f)

    def sync_state(self):
        if os.path.exists(STATE_FILE):
            try:
                with open(STATE_FILE, "r") as f:
                    self.state = json.load(f)
            except Exception:
                pass

    def measure(self):
        self.sync_state()
        
        if self.mode == 'VOLT:DC':
            return self.state.get("n1", 0.0) - self.state.get("n2", 0.0)
        elif self.mode == 'CURR:DC':
            return self.state.get("current", 0.0)
        elif self.mode == 'RES':
            # Se lee el valor calculado por circuitsim.py (única fuente de verdad)
            return self.state.get("r_measured", float('inf'))
        return 0.0

    def set_mode(self, mode):
        self.mode = mode
        self.update_json_mode()

    def reset(self):
        self.mode = 'VOLT:DC'
        self.errors.clear()
        self.update_json_mode()


class SCPIHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.dmm = self.server.dmm_instance
        self.rfile = self.connection.makefile('r', encoding='ascii', newline='\n')
        self.wfile = self.connection.makefile('w', encoding='ascii', newline='\n')

        try:
            while True:
                line = self.rfile.readline()
                if not line: break
                cmd = line.strip()
                if not cmd: continue

                resp = self.process(cmd)

                if resp is not None:
                    self.wfile.write(resp + '\n')
                    self.wfile.flush()
        finally:
            pass

    def process(self, cmd):
        parts = cmd.split(None, 1)
        head = parts[0].upper().replace(':', '')
        is_query = head.endswith('?')
        if is_query: head = head[:-1]

        if head == '*IDN': return self.dmm.idn
        if head == '*RST': self.dmm.reset(); return None
        if head == '*CLS': self.dmm.errors.clear(); return None
        if head in ('SYSTERR', 'SYSTEMERROR'): return self.dmm.pop_error()

        if head == 'CONFVOLTDC': self.dmm.set_mode('VOLT:DC'); return None
        if head == 'CONFCURRDC': self.dmm.set_mode('CURR:DC'); return None
        if head == 'CONFRES': self.dmm.set_mode('RES'); return None

        if head in ('CONF', 'FUNC'): return self.dmm.mode

        if head == 'READ':
            val = self.dmm.measure()
            if val == float('inf'):
                return "inf"
            return f"{val:.4f}"

        self.dmm.push_error(-113, f"Undefined header: {head}")
        return None


class SCPI_TCPServer(socketserver.TCPServer):
    allow_reuse_address = True
    
    def __init__(self, server_address, RequestHandlerClass, dmm_instance):
        super().__init__(server_address, RequestHandlerClass)
        self.dmm_instance = dmm_instance


def start():
    os.makedirs(MEM_DIR, exist_ok=True)
    if not os.path.exists(STATE_FILE):
        with open(STATE_FILE, "w") as f:
            json.dump({"n1": 0.0, "n2": 0.0, "n3": 0.0, "n4": 0.0, "v_res": 0.0, "v_led": 0.0, "current": 0.0, "resistencia": 0.0, "r_measured": 500.0, "led_estado": "bueno"}, f)
            
    dmm = Multimeter()
    dmm.reset()
        
    print("[DMM] Simulador iniciado. Estado reseteado.")
    with SCPI_TCPServer((INSTRUMENT_IP, INSTRUMENT_PORT), SCPIHandler, dmm) as srv:
        srv.serve_forever()

if __name__ == '__main__':
    start()