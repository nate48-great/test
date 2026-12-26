"""Print this machine's temperatures every few seconds (Windows, Linux). Ctrl+C to stop."""
import subprocess
import sys
import time
from pathlib import Path

# Windows thermal zones, readable without admin rights; values are tenths of a kelvin.
WINDOWS_QUERY = (
    "Get-CimInstance Win32_PerfFormattedData_Counters_ThermalZoneInformation | "
    "ForEach-Object { \"$($_.Name)|$($_.HighPrecisionTemperature)\" }"
)


def read_windows_temps():
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", WINDOWS_QUERY], stdout=subprocess.PIPE, text=True
    )
    return parse_windows_temps(result.stdout)


def parse_windows_temps(output):
    temps = []
    for line in output.splitlines():
        name, _, value = line.rpartition("|")
        if value.isdigit() and int(value) > 0:  # 0 means the zone reports nothing
            temps.append((name, int(value) / 10 - 273.15))
    return temps


def read_temps(root="/sys/class/thermal"):
    temps = []
    for zone in sorted(Path(root).glob("thermal_zone*")):
        try:
            name = (zone / "type").read_text().strip()
            temps.append((name, int((zone / "temp").read_text()) / 1000))
        except (OSError, ValueError):
            continue  # some zones refuse reads while their device is asleep
    return temps


def main():
    while True:
        temps = read_windows_temps() if sys.platform == "win32" else read_temps()
        if not temps:
            sys.exit("No readable temperature sensors found")
        print(time.strftime("%H:%M:%S"), *(f"{n}: {t:.1f}°C" for n, t in temps), sep="  ", flush=True)
        time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
