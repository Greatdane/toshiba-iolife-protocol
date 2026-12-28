"""Decode a Toshiba IoLIFE drum washer-dryer (0xDB) status body. See docs/washer-0xDB.md.

Usage: python3 tools/decode_0xDB.py              -> decode the sample cycle in data/
       python3 tools/decode_0xDB.py <body hex>   -> decode one 47-byte body (starts with 00)
       python3 tools/decode_0xDB.py <file.csv>   -> decode a CSV with a body_hex column
"""

import csv
import json
import sys
from pathlib import Path

MODE = {0: "none", 1: "wash_dry", 2: "wash", 3: "dry", 4: "clean_care", 5: "care"}
PROGRAM = {0: "none", 1: "standard", 2: "tub_clean", 3: "fast", 4: "careful", 5: "sixty_wash",
           6: "blanket", 7: "delicate", 8: "tub_clean_dry", 9: "memory", 10: "sterilization",
           11: "mute", 12: "soft", 13: "delicate_dryer"}
MACHINE = {0: "power_off", 1: "power_on", 2: "running", 3: "pause", 4: "finish", 0x50: "pop_up"}
STATE = {0: "before_start", 1: "washing", 2: "washing", 3: "washing", 4: "rinsing", 5: "spinning",
         6: "spinning", 7: "finished", 10: "finished", 11: "finished", 12: "standby", 13: "standby",
         14: "accepting_settings", 16: "drying", 17: "drying", 18: "drying", 19: "finished",
         20: "soft_keep", 32: "mould_protect", 33: "tub_clean", 48: "finished", 100: "paused"}
STAGES = {0x02: "wash", 0x04: "rinse", 0x08: "spin", 0x10: "dry", 0x20: "soft_keep"}


def decode(body: bytes) -> dict:
    """Decode the body of a 0x8003 status reply (UART frame bytes [16:-2])."""
    if len(body) < 47 or body[0] != 0x00:
        raise ValueError("not a 0xDB status body (expected 47+ bytes starting with 00)")
    return {
        "state": STATE.get(body[19], f"unknown({body[19]})"),
        "state_raw": body[19],
        "stages_pending": [name for bit, name in STAGES.items() if body[18] & bit],
        "mode": MODE.get(body[2], body[2]),
        "program": PROGRAM.get(body[3], body[3]),
        "remaining_s": int.from_bytes(body[23:27], "little"),
        "finish_time": f"{body[5]:02d}:{body[4]:02d}",  # decoder: reservation hour/min
        "washer_clock": f"{body[8]:02d}:{body[7]:02d}:{body[6]:02d}",
        "door_open": bool(body[27] & 0x01),
        "remaining_recalculating": bool(body[27] & 0x02),
        "drain_filter_clean": bool(body[27] & 0x04),
        "water_in_tub": bool(body[27] & 0x20),
        "over_capacity": bool(body[27] & 0x40),
        "dryer_filter_clean": bool(body[28] & 0x02),
        "error": body[20] | (body[21] << 8),
        "lock": bool(body[15] & 0x01),  # probably child lock; unconfirmed
        "machine_status": MACHINE.get(body[22], body[22]),
        "detergent_level": body[38] & 0x0F,
        "softener_level": body[39] & 0x0F,
    }


def summary(d: dict) -> str:
    return (f"{d['state']:<12} stages={','.join(d['stages_pending']) or '-':<14} "
            f"{d['mode']}/{d['program']:<9} remaining={d['remaining_s']:>5}s finish={d['finish_time']} "
            f"door={'open' if d['door_open'] else 'shut'} "
            f"{'recalculating ' if d['remaining_recalculating'] else ''}error={d['error']}")


def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else str(
        Path(__file__).resolve().parents[1] / "data" / "0xDB_drying_cycle_2026-12-28.csv")
    if not arg.endswith(".csv"):
        print(json.dumps(decode(bytes.fromhex(arg)), ensure_ascii=False, indent=2))
        return
    with open(arg, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            d = decode(bytes.fromhex(row["body_hex"]))
            print(f"{row.get('time', ''):>8}  {summary(d)}  | app: {row.get('app_state', '')}")


if __name__ == "__main__":
    main()
