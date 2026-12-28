# Toshiba IoLIFE type 0xEA: Rice cooker

Unofficial; not affiliated with Toshiba Lifestyle or Midea.

**Untested on real hardware.** Everything below comes from the app's decoder tables. Corrections from owners are welcome.

Derived from the app's decoder versions 1, 2, 3, 4, 5, 6, 7, 8, 9, 10; tables describe **version 10** (see the version table at the end).

Frames are `55 AA CC 33` UART frames sent through the IoLIFE cloud relay (see [docs/cloud-api.md](../docs/cloud-api.md)). `b[n]` is byte n of the body, after the 16-byte header; `body id` is b[0]. `type` is the frame's message type: 0x02 control, 0x03 query (replies come back as 0x8002 / 0x8003); 0x04, 0x05, 0x06 and 0x0A appear to be appliance-initiated (unconfirmed).

## Notes

- In the rice-cooker decoder the message type is written as two bytes (frame byte 14 << 8 | byte 15): `0x0280` = reply 0x8002, `0x0380` = reply 0x8003, `0x0400` = type 0x0004, `0x0A00` = type 0x000A.
- Boolean-style tables list only the 0 value; any other value is the opposite.

## Status query

- body `00`
- message type 0x0003

## Message layouts

### type 0x0280 / 0x0400 / 0x0380

| field | bytes / formula | condition |
|---|---|---|
| set_mode | `b[1]` |  |
| recipe_code | `b[3]*256 + b[2]` |  |
| rice_brand | `b[5]*256 + b[4]` |  |
| cooking_time | `b[6]` | `rice_brand == 0x0013 || rice_brand == 0x0014` |
| cooking_method | `b[6]` | `otherwise` |
| cooking_temperature | `b[7]` | `rice_brand == 0x0013 || rice_brand == 0x0014` |
| rice_hardness | `b[7]` | `otherwise` |
| water_hardness_select | `(b[8] >> 7)` |  |
| water_hardness_val | `b[9]` | `water_hardness_select == 1` |
| water_hardness_val | `(b[8] & 0x7F)` | `otherwise` |
| soak_time | `b[10]` |  |
| pump_time_correction1 | `(b[11] & 0x0F)` |  |
| pump_time_correction2 | `((b[11] & 0xF0) >> 4)` |  |
| process_time_correction1 | `(b[12] & 0x0F)` |  |
| process_time_correction2 | `((b[12] & 0xF0) >> 4)` |  |
| additional_correction1 | `(b[13] & 0x0F)` |  |
| additional_correction2 | `((b[13] & 0xF0) >> 4)` |  |
| cooking_end_time_h | `b[15]` | `(b[15] == 0xFF) && (b[14] == 0xFC || b[14] == 0xFD || b[14] == 0xFE || b[14] == 0xFF)` |
| cooking_end_time_h | `b[15] - (floor(b[15] / 0x10) * 6)` | `otherwise` |
| cooking_end_time_m | `b[14]` | `(b[15] == 0xFF) && (b[14] == 0xFC || b[14] == 0xFD || b[14] == 0xFE || b[14] == 0xFF)` |
| cooking_end_time_m | `b[14] - (floor(b[14] / 0x10) * 6)` | `otherwise` |
| cooking_course | `b[16]` |  |
| set_result | `b[17]` |  |
| error_code | `b[19]*256 + b[18]` |  |
| remain_time_h | `b[22] - (floor(b[22] / 0x10) * 6)` |  |
| remain_time_m | `b[21] - (floor(b[21] / 0x10) * 6)` |  |
| remain_time_s | `b[20] - (floor(b[20] / 0x10) * 6)` |  |
| cooking_state | `b[23]` |  |
| keep_warm_time_exceed | `((b[24] & 0x40) >> 6)` |  |
| receivable_command | `((b[25] & 0x80) >> 7)` |  |

### type 0x0A00, body id 0xFE

| field | bytes / formula | condition |
|---|---|---|
| error_code | `b[3]*256 + b[2]` |  |
| recipe_code | `b[33]*256 + b[32]` |  |
| rice_brand | `b[35]*256 + b[34]` |  |
| cooking_time | `b[36]` | `rice_brand == 0x0013 || rice_brand == 0x0014` |
| cooking_method | `b[36]` | `otherwise` |
| cooking_temperature | `b[37]` | `rice_brand == 0x0013 || rice_brand == 0x0014` |
| rice_hardness | `b[37]` | `otherwise` |
| water_hardness_select | `(b[38] >> 7)` |  |
| water_hardness_val | `b[39]` | `water_hardness_select == 1` |
| water_hardness_val | `(b[38] & 0x7F)` | `otherwise` |
| soak_time | `b[40]` |  |
| pump_time_correction1 | `(b[41] & 0x0F)` |  |
| pump_time_correction2 | `((b[41] & 0xF0) >> 4)` |  |
| process_time_correction1 | `(b[42] & 0x0F)` |  |
| process_time_correction2 | `((b[42] & 0xF0) >> 4)` |  |
| additional_correction1 | `(b[43] & 0x0F)` |  |
| additional_correction2 | `((b[43] & 0xF0) >> 4)` |  |
| cooking_end_time_h | `b[45] - (floor(b[45] / 0x10) * 6)` | `b[45] != 0xFF` |
| cooking_end_time_h | `b[45]` | `otherwise` |
| cooking_end_time_m | `b[44] - (floor(b[44] / 0x10) * 6)` | `b[44] != 0xFF` |
| cooking_end_time_m | `b[44]` | `otherwise` |
| cooking_course | `b[46]` |  |
| estimated_amount | `b[54] * 10` |  |

## Value names

- **cooking_state → cooking_state**: `0x1`=stop, `0x2`=error, `0x3`=reserved, `0x4`=soak, `0x5`=rice_cooking, `0x6`=steam, `0x7`=keep_warm, `0x8`=heat_cleaning, `0xa`=cooking, `0xc`=auto_cooking, `0x13`=reserved_app
- **keep_warm_time_exceed → keep_warm_time_exceed**: `0x0`=FALSE
- **receivable_command → receivable_command**: `0x0`=FALSE
- **dataType → function_type**: `0x280`=base
- **set_result → set_result**: `0x1`=success, `0x2`=fail1, `0x3`=fail2, `0x4`=fail3, `0x5`=fail4
- **subDataType → function_type**: `0xfe`=exception

## Version differences (parsed fields)

| version | added | removed |
|---|---|---|
| 1 | (baseline: 26 fields) | |
| 2 | - | - |
| 3 | keep_warm_time_exceed | keep_warm_exceed |
| 4 | - | - |
| 5 | - | - |
| 6 | - | - |
| 7 | receivable_command | - |
| 8 | estimated_amount | - |
| 9 | - | - |
| 10 | - | - |

Field positions stay the same across versions; newer versions add fields and values and sometimes widen a bit mask. When in doubt, decode with the newest table.

