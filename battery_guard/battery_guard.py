#!/usr/bin/python3
"""Looks after the cyberdeck's battery: warns, stops charging when the cells are too hot or cold, and shuts down before they run flat.

Runs on the Raspberry Pi 5 that sits on a Geekworm X1206 V2.0. Replaces x1206/merged-trixie-fixed.py, which counted
"running on battery" as a fault and would have switched the deck off about 9 seconds after unplugging it.

From Geekworm's X1206 hardware page: fuel gauge at I2C 0x36, GPIO 6 low = no outside power, GPIO 16 high = charging off.
Two DS18B20 temperature sensors sit against the cells, on GPIO 4 (dtoverlay=w1-gpio).
Tested only with made-up readings (test_battery_guard.py), never on the real board. Warnings go to the system log only.

It can't help while the Pi is off: the board then charges with nothing watching. That is what the thermal cut-out in the
12 V lead is for (see WIRING.md).
"""
import glob, logging, os, socket, subprocess, sys, time
from dataclasses import dataclass

LOG = logging.getLogger("battery_guard")
PERIOD = 5                      # seconds between looks

@dataclass
class Limits:
    # Cell makers allow charging from 0 to 45 C (Samsung 50E, EVE 50E). These stop 3 degrees early for sensor error and lag.
    charge_max: float = 42.0
    charge_max_resume: float = 38.0
    charge_min: float = 3.0
    charge_min_resume: float = 6.0
    # Discharging is allowed up to 60 C.
    warn_hot: float = 50.0
    stop_hot: float = 57.0
    # Volts of the four cells side by side. The makers' floor is 2.5 V.
    warn_volts: float = 3.45
    stop_volts: float = 3.20
    looks: int = 6              # this many bad looks in a row (30 s) before shutting down, so a brief dip under load doesn't
    blind_looks: int = 120      # unplugged with no sensible gauge reading for this long (10 minutes): shut down rather than guess
    sane_volts: tuple = (1.0, 4.5)          # below 2.5 V is a flat pack, not a fault; near 0 V is a fault
    sane_temp: tuple = (-55.1, 125.1)       # all that a DS18B20 can report, so a cell at 100 C counts as hot

@dataclass
class Reading:
    volts: float | None = None
    percent: float | None = None
    outside_power: bool | None = None
    temps: tuple = ()           # one per sensor; None for a sensor that didn't answer

@dataclass
class Decision:
    charge: bool
    shutdown: str | None
    warnings: tuple

class Guard:
    """The rules, with no hardware in them, so they can be tested on any computer."""
    def __init__(self, limits=None, sensors=2):
        self.L, self.sensors = limits or Limits(), sensors
        self.charge, self.low, self.hot, self.blind = False, 0, 0, 0          # charging stays off until the first good temperatures
    def look(self, r):
        L, warn = self.L, []
        temps = [t for t in r.temps if t is not None and L.sane_temp[0] < t < L.sane_temp[1]]
        volts = r.volts if r.volts is not None and L.sane_volts[0] < r.volts < L.sane_volts[1] else None
        if len(temps) < self.sensors:
            self.charge = False; warn.append(f"{len(temps)} of {self.sensors} battery temperature sensors answer; charging is off")
        else:
            hi, lo = max(temps), min(temps)
            if hi >= L.charge_max or lo <= L.charge_min: self.charge = False
            elif hi <= L.charge_max_resume and lo >= L.charge_min_resume: self.charge = True
            if not self.charge: warn.append(f"cells at {lo:.0f} to {hi:.0f} C; charging is off")
        if temps and max(temps) >= L.warn_hot: warn.append(f"battery is hot: {max(temps):.0f} C")
        self.hot = self.hot+1 if temps and max(temps) >= L.stop_hot else 0
        if volts is None: warn.append("the battery gauge gives no sensible reading")
        elif volts < L.warn_volts and r.outside_power is not True: warn.append(f"battery is low: {volts:.2f} V")
        if volts is not None: self.low = self.low+1 if volts < L.stop_volts and r.outside_power is not True else 0
        self.blind = self.blind+1 if volts is None and r.outside_power is not True else 0
        why = f"cells at {max(temps):.0f} C" if self.hot >= L.looks else f"battery at {volts:.2f} V" if volts is not None and self.low >= L.looks else "no sensible battery reading for too long while unplugged" if self.blind >= L.blind_looks else None
        return Decision(self.charge, why, tuple(warn))

class Board:
    """The real thing: gauge, two pins and the temperature sensors."""
    def __init__(self):
        import gpiod, smbus2
        from gpiod.line import Direction, Value
        self.V, self.bus = Value, smbus2.SMBus(1)
        self.pins = gpiod.request_lines("/dev/gpiochip0", consumer="battery_guard", config={
            6: gpiod.LineSettings(direction=Direction.INPUT), 16: gpiod.LineSettings(direction=Direction.OUTPUT, output_value=Value.ACTIVE)})
    def word(self, reg):
        try: a = self.bus.read_word_data(0x36, reg); return (a & 255) << 8 | a >> 8
        except OSError: return None
    def read(self):
        v, p = self.word(2), self.word(4)
        return Reading(None if v is None else v*78.125e-6, None if p is None else p/256, self.pins.get_value(6) == self.V.ACTIVE, read_temps())
    def set_charge(self, on): self.pins.set_value(16, self.V.INACTIVE if on else self.V.ACTIVE)

def read_temps(where="/sys/bus/w1/devices"):
    out = []
    for f in sorted(glob.glob(where + "/28-*/w1_slave")):
        try:
            with open(f) as h: a = h.read()
            t = int(a.rsplit("t=", 1)[1])/1000
            out.append(t if "YES" in a and t != 85.0 else None)          # 85.0 is what the chip says before its first measurement
        except (OSError, ValueError, IndexError): out.append(None)
    return tuple(out)

def tell_systemd(what):
    a = os.environ.get("NOTIFY_SOCKET")
    if a:
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as s: s.sendto(what.encode(), "\0"+a[1:] if a[0] == "@" else a)

def power_off():
    try: return subprocess.run(["systemctl", "poweroff"], timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError): return False

def run(board, guard, dry=False, looks=None, sleep=time.sleep):
    said = None; tell_systemd("READY=1")
    while looks is None or looks > 0:
        try: r = board.read()
        except Exception as e: LOG.error("could not read the board: %r", e); r = Reading()          # counts as blind: no charging, and a shutdown in the end
        d = guard.look(r)
        try: board.set_charge(d.charge)
        except Exception as e: LOG.error("could not set the charging pin: %r", e)
        tell_systemd("WATCHDOG=1")
        now = (d.charge, d.warnings and tuple(w.split(":")[0].split(" at ")[0] for w in d.warnings))
        if now != said:
            LOG.info("%s V, %s %%, outside power %s, cells %s C, charging %s", r.volts and round(r.volts, 2), r.percent and round(r.percent), r.outside_power, r.temps, "on" if d.charge else "off")
            for w in d.warnings: LOG.warning(w)
            said = now
        if d.shutdown:
            LOG.critical("shutting down: %s", d.shutdown)
            try: board.set_charge(False)
            except Exception as e: LOG.error("could not set the charging pin: %r", e)
            if dry or power_off(): return d.shutdown
            LOG.critical("the shutdown command failed; trying again")
        if looks: looks -= 1
        sleep(PERIOD)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    run(Board(), Guard(), dry="--dry-run" in sys.argv)
