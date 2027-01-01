# Data

| file | what |
|---|---|
| `0xDB_drying_cycle_2026-12-28.csv` | the drying part of a cycle, labelled with what the app showed |
| `0xDB_wash_cycle_2026-12-29.csv` | a whole wash (no drying), from pressing start to finished |
| `0xDB_drying_run_2026-12-29.csv` | a whole drying-only run, from pressing start to the door being opened |
| `0xDB_TW-127XP2R_three_cycles_2026-12-30.csv` | a second model: standard wash (with a pause), double wash & dry, tub clean & dry. Shared by [@DibbleJP](https://github.com/DibbleJP) |

## Drying cycle, 2026-12-28

`0xDB_drying_cycle_2026-12-28.csv`: 37 status replies from a TW-127XP4L(W) during the drying
part of a 標準 (standard) course, read about once a minute through the cloud relay.

| column | |
|---|---|
| date, time | local time (JST) of the reply |
| app_state | what the IoLIFE app showed at that moment |
| body_hex | the 47-byte reply body (the UART frame without its 16-byte header and 2-byte CRC) |

Readings: 18:43 and 18:51 (drying, counting down; from an earlier run, the first without seconds), then every minute from 19:58 to 20:30
(recalculating, countdown, soft keep), then 20:33 and 20:34 (finished, door opened).

Decode with the table in [docs/washer-0xDB.md](../docs/washer-0xDB.md). For example, the
remaining time is bytes 23–26, little-endian: the first row's `79 09 00 00` is 2425 s.

## Wash cycle, 2026-12-29

`0xDB_wash_cycle_2026-12-29.csv`: 59 status replies from the same TW-127XP4L(W), one a minute,
for a 標準 (standard) wash without drying, recorded by the
[Home Assistant integration](https://github.com/Greatdane/ha-toshiba-iolife)'s capture file.

| column | |
|---|---|
| date, time | local time (JST) of the reply |
| state | the state decoded from byte 19 (the app was not watched for every row) |
| body_hex | the 47-byte reply body |

Sequence: before start 13:57 (door open, course set, I confirmed in the app that no time is
shown yet), washing 13:59, rinsing 14:30, spinning 14:44, finished 14:50. Points worth noting:

- The first reading after pressing start (13:59:19) has the remaining time `EE EE EE EE`: a
  placeholder while the washer calculates it. A decoder should treat it as unknown.
- Byte 18 (stages still to come) goes `0E` → `0C` → `08` → `00` as wash, rinse and spin finish.
- Before start, the remaining-time bytes already hold an estimate (5244 s), which the app does
  not show.

## Drying run, 2026-12-29

`0xDB_drying_run_2026-12-29.csv`: 132 status replies from the same TW-127XP4L(W), one a minute,
for a drying-only run started right after the wash above, recorded by the Home Assistant
integration's capture file. Same columns as the wash cycle.

Sequence: drying 15:01, soft keep 17:01, finished 17:11 (door opened). Points worth noting:

- The first reading after pressing start again has the remaining time `EE EE EE EE`. The
  integration (0.4.0 onwards) showed it as unknown.
- Byte 19 is `0x11` on that first reading, then `0x12` while drying, `0x14` in soft keep and
  `0x0B` when finished; the wash cycle ended with `0x07` instead.
- Byte 18 (stages still to come) goes `30` → `20` → `00` as drying and soft keep finish.
- The first estimate was 6419 s (107 minutes). The washer recalculated three times
  (byte 27 bit `0x02` set for a few minutes each, around 15:42, 15:55 and 16:38), and drying
  ended at 17:01, two hours after start: about 13 minutes longer than the first estimate.
- Byte 27 bit `0x01` (door open) is set from 17:11.

## TW-127XP2R(W), three cycles, 2026-12-30

Shared by [@DibbleJP](https://github.com/DibbleJP) in
[#1](https://github.com/Greatdane/toshiba-iolife-protocol/issues/1), recorded with the Home
Assistant integration's capture file (0.4.1): 550 status replies, one a minute, from 08:37 to
17:58 (finished from 17:06). Same columns as the wash cycle. The owner reports that everything the integration showed
looked right.

1. **Standard wash** (course `0x01`), 08:37–09:20: washing, **paused** 08:44–08:47 (byte 19
   `0x64`), washing, rinsing, spinning, finished (`0x07`).
2. **Double wash & dry** (course `0x13`, auto twice wash), 09:43–13:08: washing, rinsing,
   spinning, drying, soft keep. Stages still to come (byte 18) start at `3E` (wash, rinse,
   spin, dry, soft keep).
3. **Tub clean & dry** (course `0x02`, shown as `0x08` tub clean with drying when finished),
   13:09–17:06: byte 19 is `0x21` (tub clean) throughout, with byte 18 counting down `0E` →
   `0C` → `08`, then finished (`0x0B`).

What this confirms, beyond the TW-127XP4L samples:

- The TW-127XP2R(W) uses the same 47-byte status layout.
- The **paused** (`0x64`) and **tub clean** (`0x21`) states, seen on hardware for the first time.
- Drum washers use course codes from the wider course table (here `0x13`).
- The `EE EE EE EE` remaining-time placeholder on the first reading after start.

## Share your own

Readings from other models and appliance types are very welcome: please use the
[share appliance data](https://github.com/Greatdane/toshiba-iolife-protocol/issues/new?template=appliance-data.yml)
issue form. It asks what the appliance was doing at the time, which is what turns bytes into
meaning, and reminds you to leave out personal details.
