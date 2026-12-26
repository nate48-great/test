"""Print this machine's temperatures every 2 seconds (Linux). Ctrl+C to stop."""
import sys
import time
from pathlib import Path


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
        temps = read_temps()
        if not temps:
            sys.exit("No readable temperature sensors in /sys/class/thermal")
        print(time.strftime("%H:%M:%S"), *(f"{n}: {t:.1f}°C" for n, t in temps), sep="  ", flush=True)
        time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
