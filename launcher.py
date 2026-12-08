import subprocess
import sys
import time
import os
import signal

def main():
    # Aseguramos que estamos en la raíz del proyecto
    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)

    print("Iniciando Simuladores...")
    
    # Lista para guardar los procesos y poder cerrarlos después
    procesos = []

    try:
        # 1. Iniciar Fuente
        print("  -> Arrancando Power Supply (PS)...")
        p_ps = subprocess.Popen([sys.executable, "-m", "sim.pssim"])
        procesos.append(p_ps)
        time.sleep(0.5)

        # 2. Iniciar Multímetro
        print("  -> Arrancando Multimeter (DMM)...")
        p_dmm = subprocess.Popen([sys.executable, "-m", "sim.dmmsim"])
        procesos.append(p_dmm)
        time.sleep(0.5)

        # 3. Iniciar Circuito
        print("  -> Arrancando Circuit Simulator...")
        p_circuit = subprocess.Popen([sys.executable, "-m", "sim.circuitsim"])
        procesos.append(p_circuit)
        time.sleep(0.5)

        # 4. Iniciar la GUI (esta se queda en primer plano bloqueando el script)
        print("  -> Arrancando GUI...\n")
        p_gui = subprocess.Popen([sys.executable, "-m", "gui.gui"])
        procesos.append(p_gui)
        
        # El script esperará aquí hasta que cierres la ventana de la GUI
        p_gui.wait()

    except KeyboardInterrupt:
        print("\nInterrupción manual detectada (Ctrl+C).")
    finally:
        print("\nCerrando todos los procesos...")
        for p in procesos:
            p.terminate() # Envía la señal de cierre
            p.wait()      # Espera a que se cierre
        print("¡Simuladores y GUI cerrados correctamente!")

if __name__ == "__main__":
    main()