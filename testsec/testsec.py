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
    return {"pass_resistance": False, "pass_power_on": False}

# TESTS
def test_tc01_validate_resistance(ps, dmm, station_state):
    """
    TC-01: CRITICAL TEST. Validates that the LED is not burnt out.
    If it fails, all subsequent tests are skipped.
    """
    ps.set_output(False)
    time.sleep(0.5)
    dmm.configure('RES')
    time.sleep(0.5)
    reading = dmm.read()
    
    print(f"\n[TC-01] DMM Reading (Resistance): {reading} Ω")

    if reading == float('inf'):
        pytest.fail("Critical Failure: Open circuit / Burnt LED (Infinity).")
    if reading == 0.0:
        pytest.fail("Critical Failure: Short circuit resistance (0 Ω).")
    if reading < 100.0:
        pytest.fail(f"Critical Failure: Resistance out of range ({reading} Ω).")

    station_state["pass_resistance"] = True
    print("[TC-01] OK: Resistance in valid range. (Proceeding to next phase)")


def test_tc02_safe_power_on(ps, station_state):
    """
    TC-02: CRITICAL TEST. Validates that the power supply turns on without tripping protection.
    """
    if not station_state["pass_resistance"]:
        pytest.skip("TC-01 failed. Cannot test power-on if the DUT is broken.")

    ps.set_voltage(5.0)
    ps.set_current(0.020)
    ps.set_output(True)
    time.sleep(1.0) 
    
    print(f"\n[TC-02] PS Voltage: {ps.get_voltage()} V")
    print(f"[TC-02] PS Current Limit: {ps.get_current() * 1000:.1f} mA")
    print(f"[TC-02] PS Output: {'ON' if ps.get_output() else 'OFF'}")

    if not ps.get_output():
        pytest.fail("Critical Failure: Power supply output did not activate (possible OCP).")

    error_msg = ps.get_error()
    print(f"[TC-02] SCPI Error reported: {error_msg}")
    
    if not error_msg.startswith("0,"):
        pytest.fail(f"Critical Failure: Power supply reported an error: {error_msg}")

    station_state["pass_power_on"] = True
    print("[TC-02] OK: Power supply turned on without errors. (Proceeding to next phase)")


def test_tc03_measure_led_voltage(ps, dmm, station_state):
    """
    TC-03: Voltage Measurement. Only runs if TC-01 and TC-02 passed.
    """
    if not (station_state["pass_resistance"] and station_state["pass_power_on"]):
        pytest.skip("Previous critical tests failed. Skipping voltage measurement.")

    ps.set_voltage(5.0)
    ps.set_output(True)
    dmm.configure('VOLT:DC')
    time.sleep(1.0)
    voltage = dmm.read()
    
    print(f"\n[TC-03] DMM Reading (Voltage): {voltage:.2f} V")
    assert 1.8 <= voltage <= 2.2, f"Failure: Voltage out of range ({voltage:.2f} V)"
    print("[TC-03] OK: Voltage within range.")


def test_tc04_measure_current(ps, dmm, station_state):
    """
    TC-04: Current Measurement. Only runs if TC-01 and TC-02 passed.
    """
    if not (station_state["pass_resistance"] and station_state["pass_power_on"]):
        pytest.skip("Previous critical tests failed. Skipping current measurement.")

    ps.set_voltage(5.0)
    ps.set_current(0.020)
    ps.set_output(True)
    time.sleep(2.0) 
    dmm.configure('CURR:DC')
    time.sleep(1.0)
    current = dmm.read()
    
    print(f"\n[TC-04] DMM Reading (Current): {current * 1000:.2f} mA")
    assert 0.018 <= current <= 0.022, f"Failure: Current out of range ({current*1000:.1f} mA)"
    print("[TC-04] OK: Current within range.")