# Drum washer-dryer (0xDB): status guide

Tested on a **TW-127XP4L(W)** (IoLIFE `pluginType` 0xDB24) in December 2026, read-only,
through the cloud relay described in [cloud-api.md](cloud-api.md). The full field list is in
[specs/DB.md](../specs/DB.md); this page covers the fields that matter for a dashboard and what
they did during a real cycle.

## Query and reply

- Query: message type `0x0003`, body `00`, so the frame is `55aacc330f0001db000000000000030000e687`.
- Reply: message type `0x8003`, a 47-byte body starting with `00`. Byte numbers below count
  from the start of the body (`b[0]` = `00`).
- Washer switched off: no reply; the relay returns error **1307** and the appliance list shows
  `onlineStatus=0`. Treat this as "off", not as an error.

## Useful fields

| byte | field | notes |
|---|---|---|
| 19 | **state** (process detail) | see the table below; this is what the app's display uses |
| 18 | stages still to run, including the current one | bits: `0x02` wash, `0x04` rinse, `0x08` spin, `0x10` dry, `0x20` soft keep |
| 23–26 | remaining time, seconds (LE) | |
| 5, 4 | estimated finish time, hour and minute | named reservation hour/minute in the decoder; while running it held the app's "about HH:MM" (〜頃) finish time |
| 8, 7, 6 | washer clock, hour, minute and second | |
| 27 | flags | `0x01` door open, `0x02` remaining time being recalculated (残り時間見直し中), `0x04` drain filter needs cleaning, `0x20` water in tub, `0x40` over capacity |
| 28 | flags | `0x01` drain filter care, `0x02` dryer filter needs cleaning |
| 2 | mode | 0 none, 1 wash + dry, 2 wash, 3 dry (newer versions: 4 clean care, 5 care) |
| 3 | course | 1 standard (標準), 2 tub clean, 3 fast, 4 careful, 5 sixty wash, 6 blanket, 7 delicate, … (full list in the spec) |
| 20–21 | error code (LE) | 0 = none |
| 15 | settings bits | `0x01` lock (probably child lock; not observed), `0x04` buzzer, `0x40` 15-minute hot water; read `0x40` throughout on the tested washer |
| 38, 39 | detergent / softener level for auto-dosing models | low nibble |
| 22 | machine status | read `0x50` throughout on this washer (the newest app version names it `pop_up`); the app ignores it, so use byte 19 |

### State (byte 19)

| value | app label | meaning |
|---|---|---|
| 0 | スタート前 | before start |
| 1–3 | 洗い中 | washing |
| 4 | すすぎ中 | rinsing |
| 5–6 | 脱水中 | spinning |
| 16–18 | 乾燥中 | drying |
| 20 | ソフトキープ中 | soft keep (anti-crease tumbling after drying) |
| 7, 10, 11, 19, 48 | 終了 | finished |
| 12–13 | 待機中 | standby |
| 14 | 設定受付中 | accepting settings |
| 32 | カビプロテクト運転中 | mould protection |
| 33 | 槽クリーン運転中 | tub clean |
| 100 | 一時停止中 | paused |

## A real cycle (標準 course, drying, 2026-12-28)

All replies are in [data/](../data/README.md).

| time | byte 19 | byte 18 | remaining | byte 27 | app |
|---|---|---|---|---|---|
| 18:43 | 18 drying | `0x30` dry + soft keep | 2425 s | `00` | 乾燥中, finish ~19:23 |
| 19:58–20:13 | 18 drying | `0x30` | held at 900 s | `02` | 残り時間見直し中 (finish time moves forward each minute) |
| 20:14–20:27 | 18 drying | `0x30` | counting down | `00` | 乾燥中 |
| 20:28 | 20 soft keep | `0x20` | 0 | `00` | ソフトキープ中 / 運転が終了しました |
| 20:33 (after pressing unlock) | 11 finished | `0x00` | 0 | `00` | 運転終了 |
| 20:34 | 11 finished | `0x00` | 0 | `01` door open | |
| later | (no reply) | | | | washer powered itself off: error 1307 |

## Observed on real machines

Seen so far on a TW-127XP4L(W) and a TW-127XP2R(W) (all replies in [data/](../data/README.md)):
before start (0), washing (1–3), rinsing (4), spinning (5), drying (16–18), soft keep (20),
finished (7 after a wash, 11 after drying or tub clean), tub clean (33) and paused (100).
The first reading after pressing start reports the remaining time as `EE EE EE EE` while the
washer calculates it; treat it as unknown.

## Not yet observed

Reservation (timer) start, errors, mould protection and the on-but-idle (standby) state.
Contributions are welcome through the
[share appliance data](https://github.com/Greatdane/toshiba-iolife-protocol/issues/new?template=appliance-data.yml)
form.
