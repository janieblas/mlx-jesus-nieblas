import socketserver
import json
import os

INSTRUMENT_IP = '127.0.0.1'
INSTRUMENT_PORT = 5010
MEM_DIR = "sim/mem"
STATE_FILE = os.path.join(MEM_DIR, "ps_state.json")
DMM_STATE_FILE = os.path.join(MEM_DIR, "dmm_state.json")

class PowerSupply:
    def __init__(self):
        self.idn = "SIMULADOR,PS1000,SN0001,1.0"
        self.voltage = 0.0
        self.current = 1.0
        self.output = False
        self.ovp = 33.0
        self.ocp = 5.5
        self.errors = []

    def push_error(self, code, msg):
        self.errors.append(f'{code},"{msg}"')

    def pop_error(self):
        return self.errors.pop(0) if self.errors else '0,"No error"'

    def save_state(self):
        os.makedirs(MEM_DIR, exist_ok=True)
        state = {"voltage": self.voltage, "current": self.current, "output": self.output}
        if self.errors:
            state["error"] = self.errors[-1]
        with open(STATE_FILE, "w") as f:
            json.dump(state, f)

    def sync_state_from_file(self):
        if not os.path.exists(STATE_FILE):
            return
        try:
            with open(STATE_FILE, "r") as f:
                state = json.load(f)
                self.voltage = state.get("voltage", self.voltage)
                self.current = state.get("current", self.current)
                self.output = state.get("output", self.output)
                if "error" in state and state["error"] not in self.errors:
                    self.errors.append(state["error"])
        except Exception:
            pass

    def check_ocp(self):
        if not self.output:
            return False
        
        if os.path.exists(DMM_STATE_FILE):
            try:
                with open(DMM_STATE_FILE, "r") as f:
                    corriente_dut = json.load(f).get("current", 0.0)
                    if corriente_dut > self.current:
                        self.output = False
                        self.push_error(-221, "OCP: Overcurrent Protection Tripped")
                        self.save_state()
                        return True
            except Exception:
                pass
        return False

    def reset(self):
        self.voltage = 0.0
        self.current = 1.0
        self.output = False
        self.ovp = 33.0
        self.ocp = 5.5
        self.errors.clear()
        self.save_state()

    def set_voltage(self, v):
        if not (0 <= v <= 30):
            self.push_error(-222, "Data out of range")
            return
        self.voltage = round(v, 2)
        self.save_state()

    def set_current(self, i):
        if not (0 <= i <= 5):
            self.push_error(-222, "Data out of range")
            return
        self.current = round(i, 3)
        self.save_state()

    def set_output(self, state):
        self.output = state
        self.save_state()


class SCPIHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.ps = self.server.ps_instance
        self.rfile = self.connection.makefile('r', encoding='ascii', newline='\n')
        self.wfile = self.connection.makefile('w', encoding='ascii', newline='\n')

        try:
            while True:
                self.ps.check_ocp()
                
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
        self.ps.sync_state_from_file()
        
        parts = cmd.split(None, 1)
        head = parts[0].upper().replace(':', '')
        arg = parts[1].strip() if len(parts) > 1 else ''
        is_query = head.endswith('?')
        if is_query: head = head[:-1]

        if head == '*IDN': return self.ps.idn
        if head == '*RST': self.ps.reset(); return None
        if head == '*CLS': self.ps.errors.clear(); self.ps.save_state(); return None

        if head in ('VOLT', 'SOURVOLT'):
            if is_query: return f"{self.ps.voltage:.2f}"
            try: self.ps.set_voltage(float(arg))
            except ValueError: self.ps.push_error(-104, "Data type error")
            return None

        if head in ('CURR', 'SOURCURR'):
            if is_query: return f"{self.ps.current:.3f}"
            try: self.ps.set_current(float(arg))
            except ValueError: self.ps.push_error(-104, "Data type error")
            return None

        if head in ('OUTP', 'OUTPUT'):
            if is_query: return "1" if self.ps.output else "0"
            a = arg.upper()
            if a in ('ON', '1'): self.ps.set_output(True)
            elif a in ('OFF', '0'): self.ps.set_output(False)
            else: self.ps.push_error(-224, "Illegal parameter value")
            return None

        if head in ('OVP', 'VOLTPROT'):
            if is_query: return f"{self.ps.ovp:.2f}"
            try: self.ps.ovp = round(float(arg), 2); self.ps.save_state()
            except ValueError: self.ps.push_error(-104, "Data type error")
            return None

        if head in ('OCP', 'CURRPORT'):
            if is_query: return f"{self.ps.ocp:.3f}"
            try: self.ps.ocp = round(float(arg), 3); self.ps.save_state()
            except ValueError: self.ps.push_error(-104, "Data type error")
            return None

        if head in ('SYSTERR', 'SYSTEMERROR'):
            self.ps.sync_state_from_file()
            return self.ps.pop_error()

        self.ps.push_error(-113, f"Undefined header: {head}")
        return None


class SCPI_TCPServer(socketserver.TCPServer):
    allow_reuse_address = True
    
    def __init__(self, server_address, RequestHandlerClass, ps_instance):
        super().__init__(server_address, RequestHandlerClass)
        self.ps_instance = ps_instance


def start():
    os.makedirs(MEM_DIR, exist_ok=True)
    fuente = PowerSupply()
    fuente.reset()
    
    print("[PS] Simulador iniciado en 0V, Output OFF.")
    with SCPI_TCPServer((INSTRUMENT_IP, INSTRUMENT_PORT), SCPIHandler, fuente) as srv:
        srv.serve_forever()

if __name__ == '__main__':
    start()