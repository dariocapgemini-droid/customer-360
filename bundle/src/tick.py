"""Placeholder task for the simulation job.

Later this reads the simulated calendar from state.json, generates one service's
exports and advances the calendar. For now it only proves the deploy path works.
"""

from datetime import datetime
from zoneinfo import ZoneInfo


def main() -> None:
    now = datetime.now(ZoneInfo("Europe/Stockholm"))
    print(f"Trattoria Vasastan simulation tick at {now:%Y-%m-%d %H:%M} (Europe/Stockholm)")


if __name__ == "__main__":
    main()
