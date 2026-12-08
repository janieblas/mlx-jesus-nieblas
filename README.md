# Test Station Simulator - Hardware in the Loop (HIL)

Este proyecto es una aplicación de Python diseñada para simular una estación de pruebas automatizada de manufactura (Automated Test Equipment - ATE). Utiliza una arquitectura desacoplada para simular instrumentos de medición (Fuente de Poder y Multímetro) y un circuito físico (DUT - Device Under Test), permitiendo la validación automatizada mediante `pytest`.

## 1. Diagrama de Conexión Física (Setup)

El siguiente diagrama muestra cómo se conecta lógicamente la estación de pruebas. Un script de automatización (PC) se comunica por red (TCP) con los simuladores de instrumentos, los cuales están "cableados" virtualmente al circuito bajo prueba. La interfaz gráfica (GUI) actúa como un panel de monitoreo en tiempo real.

![Setup Diagram](doc/img/SETUP%20diagram.png)

## 2. Arquitectura del Software

El proyecto está construido bajo un patrón de diseño desacoplado. La comunicación entre el simulador físico y la interfaz gráfica se realiza a través de un "bus de datos" basado en archivos JSON, mientras que la automatización de pruebas se comunica con los instrumentos mediante Sockets TCP utilizando el estándar SCPI (Standard Commands for Programmable Instruments).

![Architecture Diagram](doc/img/diagram%20files.png)

### Componentes Principales:

*   **`testsec.py` (Pytest):** El motor de pruebas automatizadas. Ejecuta los casos de prueba (TC-01 a TC-04) para validar el circuito.
*   **`PSLib.py` / `DMMLib.py` (Librerías Cliente):** Clases que actúan como drivers. Ocultan la complejidad de los sockets TCP y envían comandos SCPI a los simuladores.
*   **`PSSim.py` / `DMMSim.py` (Simuladores de Instrumentos):** Servidores TCP que emulan el comportamiento de una fuente de poder real (incluyendo protecciones OCP) y un multímetro.
*   **`CircuitSim.py` (Simulador Físico):** El corazón del sistema. Calcula la Ley de Ohm y el comportamiento del LED basándose en el estado de la fuente y la configuración del DUT.
*   **`gui.py` y Paneles (GUI):** Interfaz gráfica construida con Tkinter que monitorea el estado de los archivos JSON y dibuja el circuito y las mediciones en tiempo real sin bloquear el sistema.

## 3. Características Técnicas Destacadas

*   **Programación Orientada a Objetos (POO):** Uso de herencia, encapsulamiento y abstracción para los instrumentos y componentes de la interfaz.
*   **Protocolo SCPI sobre TCP:** Simulación fiel de la comunicación con instrumentación real.
*   **Arquitectura Basada en Archivos (JSON):** Permite que múltiples procesos (física, GUI, instrumentos) compartan estado sin bloquearse entre sí.
*   **Testing Automatizado:** Uso de `pytest` con *fixtures* para gestionar el ciclo de vida de las conexiones y validación con lógica *fail-fast*.