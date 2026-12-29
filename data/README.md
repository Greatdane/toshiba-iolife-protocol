# Data

| file | what |
|---|---|
| `0xDB_drying_cycle_2026-12-28.csv` | the drying part of a cycle, labelled with what the app showed |
| `0xDB_wash_cycle_2026-12-29.csv` | a whole wash (no drying), from pressing start to finished |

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

## Share your own

Readings from other models and appliance types are very welcome: please use the
[share appliance data](https://github.com/Greatdane/toshiba-iolife-protocol/issues/new?template=appliance-data.yml)
issue form. It asks what the appliance was doing at the time, which is what turns bytes into
meaning, and reminds you to leave out personal details.
