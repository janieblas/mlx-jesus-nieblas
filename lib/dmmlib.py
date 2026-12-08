import socket

class Multimeter:
    MODES = ('VOLT:DC', 'VOLT:AC', 'CURR:DC', 'CURR:AC', 'RES')

    def __init__(self, host: str, port: int, timeout: float = 2.0):

        self.host = host
        self.port = port
        self.timeout = timeout
        self.sock = None
        self._buf = b""

    def open(self):
        """Abre la comunicación TCP con el instrumento."""
        if self.sock:
            return
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        self.sock.settimeout(self.timeout)
        self._buf = b""

    def close(self):
        """Cierra la comunicación TCP."""
        if self.sock:
            self.sock.close()
            self.sock = None

    def _write(self, cmd: str):
        if not self.sock:
            raise ConnectionError("Puerto cerrado. Llama a open() primero.")
        self.sock.sendall((cmd + "\n").encode("ascii"))

    def _readline(self) -> str:
        while b"\n" not in self._buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("El instrumento cerró la conexión.")
            self._buf += chunk
        line, self._buf = self._buf.split(b"\n", 1)
        return line.decode("ascii").strip()

    def _query(self, cmd: str) -> str:
        self._write(cmd)
        return self._readline()

    # SISTEMA 
    def idn(self) -> str:
        return self._query("*IDN?")

    def reset(self):
        self._write("*RST")

    def clear(self):
        self._write("*CLS")

    def get_error(self) -> str:
        return self._query("SYST:ERR?")

    def check_error(self):
        err = self.get_error()
        if not err.startswith("0,"):
            raise RuntimeError(f"Error SCPI en Multimeter: {err}")

    # CONFIGURACIÓN 
    def configure(self, mode: str):
        mode = mode.upper()
        if mode not in self.MODES:
            raise ValueError(f"Modo inválido: {mode}. Usa uno de {self.MODES}")
        self._write(f"CONF{mode.replace(':', '')}")
        self.check_error()

    def get_mode(self) -> str:
        return self._query("CONF?")

    # LECTURA 
    def read(self) -> float:
        val = self._query("READ?")
        self.check_error()
        return float(val)