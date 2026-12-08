import os
import sys
import subprocess
import platform

def run_command(cmd, shell=False):
    """Ejecuta un comando y verifica si hubo errores."""
    print(f"Ejecutando: {' '.join(cmd)}")
    result = subprocess.run(cmd, shell=shell)
    if result.returncode != 0:
        print(f"Error al ejecutar: {' '.join(cmd)}")
        sys.exit(1)

def main():
    print("=== CONFIGURACIÓN DEL ENTORNO VIRTUAL (MOLEX) ===")
    
    # 1. Determinar el sistema operativo
    is_windows = platform.system() == "Windows"
    venv_dir = ".venv"
    
    # 2. Crear el entorno virtual si no existe
    if not os.path.exists(venv_dir):
        print(f"\n[1/4] Creando entorno virtual en '{venv_dir}'...")
        run_command([sys.executable, "-m", "venv", venv_dir])
    else:
        print(f"\n[1/4] El entorno virtual '{venv_dir}' ya existe. Omitiendo creación.")

    # 3. Determinar las rutas del python y pip del entorno virtual
    if is_windows:
        python_exe = os.path.join(venv_dir, "Scripts", "python.exe")
        pip_exe = os.path.join(venv_dir, "Scripts", "pip.exe")
    else:
        python_exe = os.path.join(venv_dir, "bin", "python")
        pip_exe = os.path.join(venv_dir, "bin", "pip")

    # Verificar que el python del venv exista
    if not os.path.exists(python_exe):
        print(f"Error: No se encontró el ejecutable de Python en {python_exe}")
        sys.exit(1)

    # 4. Actualizar pip
    print("\n[2/4] Actualizando pip...")
    run_command([python_exe, "-m", "pip", "install", "--upgrade", "pip"])

    # 5. Instalar dependencias
    req_file = "requirements.txt"
    if os.path.exists(req_file):
        print(f"\n[3/4] Instalando dependencias desde '{req_file}'...")
        run_command([python_exe, "-m", "pip", "install", "-r", req_file])
    else:
        print(f"\n[3/4] ADVERTENCIA: No se encontró '{req_file}'. Saltando instalación de dependencias.")

    # 6. Verificación final
    print("\n[4/4] Verificando instalación...")
    run_command([python_exe, "-m", "pip", "list"])

    print("\n=== ¡ENTORNO LISTO! ===")
    if is_windows:
        print("Para activarlo en tu terminal actual, ejecuta:")
        print(f"  .\\{venv_dir}\\Scripts\\activate")
    else:
        print("Para activarlo en tu terminal actual, ejecuta:")
        print(f"  source {venv_dir}/bin/activate")
    print("\nLuego puedes correr tus tests con:")
    print("  python -m pytest testsec/testsec.py -v -s")

if __name__ == "__main__":
    main()