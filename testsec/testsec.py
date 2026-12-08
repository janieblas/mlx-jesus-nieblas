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

@pytest.fixture(scope="session")
def station_state():
    #critical tets
    return {"pass_resistance": False}


"""
TC-01: CRITICAL TEST. Validates that the LED is not burnt out.
If it fails, all subsequent tests are skipped.
"""
def test_tc01_validate_resistance(ps, dmm, station_state):
    R_MIN = 450.0
    R_MAX = 550.0  

    ps.set_output(False)
    time.sleep(0.5)
    dmm.configure('RES')
    time.sleep(0.5)
    reading = dmm.read()

    print(f"\n[TC-01] DMM Reading (Resistance): {reading} Ω")

    if not (R_MIN <= reading <= R_MAX):
        pytest.fail(
            f"Critical Failure: Resistance out of range "
            f"({reading} Ω, expected {R_MIN} – {R_MAX} Ω)."
        )

    station_state["pass_resistance"] = True
    print("[TC-01] OK: Resistance in valid range. (Proceeding to next phase)")


"""
TC-02: Voltage Measurement. Only runs if TC-01 and TC-02 passed.
"""
def test_tc02_measure_led_voltage(ps, dmm, station_state):
    if not (station_state["pass_resistance"]):
        pytest.skip("Previous critical tests failed. Skipping voltage measurement.")

    ps.set_voltage(5.0)
    ps.set_output(True)
    dmm.configure('VOLT:DC')
    time.sleep(1.0)
    voltage = dmm.read()
    
    print(f"\n[TC-02] DMM Reading (Voltage): {voltage:.2f} V")
    assert 1.8 <= voltage <= 2.2, f"Failure: Voltage out of range ({voltage:.2f} V)"
    print("[TC-03] OK: Voltage within range.")


"""
TC-03: Current Measurement. Only runs if TC-01 and TC-02 passed.
"""
def test_tc03_measure_current(ps, dmm, station_state):
    if not (station_state["pass_resistance"]):
        pytest.skip("Previous critical tests failed. Skipping current measurement.")

    ps.set_voltage(5.0)
    ps.set_current(0.020)
    ps.set_output(True)
    time.sleep(2.0) 
    dmm.configure('CURR:DC')
    time.sleep(1.0)
    current = dmm.read()
    
    print(f"\n[TC-03] DMM Reading (Current): {current * 1000:.2f} mA")
    assert 0.018 <= current <= 0.022, f"Failure: Current out of range ({current*1000:.1f} mA)"
    print("[TC-04] OK: Current within range.")