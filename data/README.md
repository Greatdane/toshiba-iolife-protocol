# Data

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
