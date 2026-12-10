import pytest
import time
from lib.pslib import PowerSupply
from lib.dmmlib import Multimeter

# FIXTURES
@pytest.fixture
def ps():
    inst = PowerSupply(host='127.0.0.1', port=5010)
    inst.open()
    inst.reset()
    yield inst
    try:
        inst.clear()
        inst.set_output(False)
    except Exception:
        pass
    inst.close()

@pytest.fixture
def dmm():
    inst = Multimeter(host='127.0.0.1', port=5020)
    inst.open()
    inst.reset()
    yield inst
    inst.close()


"""
TC-01: Verify that the LED is not burnt out (no open circuit).
"""
def test_tc01_led_not_burnt(ps, dmm):
    ps.set_output(False)
    time.sleep(0.5)
    dmm.configure('RES')
    time.sleep(0.5)
    reading = dmm.read()

    print(f"\n[TC-01] DMM Reading (Resistance): {reading} Ω")
    assert reading != float('inf'), "LED burnt (OL reading)."
    print("[TC-01] OK: LED not burnt.")


"""
TC-02: Measure the LED voltage with the power supply set to 5 V.
"""
def test_tc02_measure_led_voltage(ps, dmm):
    ps.set_voltage(5.0)
    ps.set_output(True)
    dmm.configure('VOLT:DC')
    time.sleep(1.0)
    voltage = dmm.read()

    print(f"\n[TC-02] DMM Reading (Voltage): {voltage:.2f} V")
    assert 1.8 <= voltage <= 2.2, f"Failure: Voltage out of range ({voltage:.2f} V)"
    print("[TC-02] OK: Voltage within range.")


"""
TC-03: Measure the circuit current with the power supply set to 5 V.
"""
def test_tc03_measure_current(ps, dmm):
    ps.set_voltage(5.0)
    ps.set_current(0.020)
    ps.set_output(True)
    time.sleep(2.0)
    dmm.configure('CURR:DC')
    time.sleep(1.0)
    current = dmm.read()

    print(f"\n[TC-03] DMM Reading (Current): {current * 1000:.2f} mA")
    assert 0.018 <= current <= 0.022, f"Failure: Current out of range ({current*1000:.1f} mA)"
    print("[TC-03] OK: Current within range.")