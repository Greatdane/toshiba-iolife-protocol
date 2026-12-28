# Toshiba IoLIFE type 0xBF: Microwave / steam oven range

Unofficial; not affiliated with Toshiba Lifestyle or Midea.

**Untested on real hardware.** Everything below comes from the app's decoder tables. Corrections from owners are welcome.

Derived from the app's decoder versions 2, 3, 4, 5, 6, 7, 8, 9; tables describe **version 9** (see the version table at the end).

Frames are `55 AA CC 33` UART frames sent through the IoLIFE cloud relay (see [docs/cloud-api.md](../docs/cloud-api.md)). `b[n]` is byte n of the body, after the 16-byte header; `body id` is b[0]. `type` is the frame's message type: 0x02 control, 0x03 query (replies come back as 0x8002 / 0x8003); 0x04, 0x05, 0x06 and 0x0A appear to be appliance-initiated (unconfirmed).

## Status query

- body `00`
- message type 0x0003

## Message layouts

### type 0x02, body id 0x00

| field | bytes / formula | condition |
|---|---|---|
| recipe_number | `b[2]+b[1]*256` |  |
| process_number | `b[3]` |  |
| menu_code | `b[5]+b[4]*256` |  |
| cooking_time_1 | `b[7]+b[6]*256` | `menu type of menu_code is 1` |
| cooking_time_2 | `b[9]+b[8]*256` | `menu type of menu_code is 1` |
| cooking_temp_or_power_1 | `b[11]+b[10]*256` | `menu type of menu_code is 1` |
| cooking_temp_or_power_2 | `b[13]+b[12]*256` | `menu type of menu_code is 1` |
| cooking_strength | `b[7]+b[6]*256` | `otherwise` |

### type 0x04 / 0x03, body id 0x00

| field | bytes / formula | condition |
|---|---|---|
| recipe_number | `b[2]+b[1]*256` |  |
| process_number | `b[3]` |  |
| menu_code | `b[5]+b[4]*256` |  |
| cooking_time_1 | `b[7]+b[6]*256` | `menu type of menu_code is 1` |
| cooking_time_2 | `b[9]+b[8]*256` | `menu type of menu_code is 1` |
| cooking_temp_or_power_1 | `b[11]+b[10]*256` | `menu type of menu_code is 1` |
| cooking_temp_or_power_2 | `b[13]+b[12]*256` | `menu type of menu_code is 1` |
| cooking_strength | `b[7]+b[6]*256` | `otherwise` |
| screen_setting | `(b[14] & 0x0f)` |  |
| new_menu_announcement | `((b[14] >> 4) & 0x03)` |  |
| finish_adjustment_memory | `((b[14] >> 6) & 0x03)` |  |
| error_code_2 | `b[16]*256+b[15]` |  |
| screen_type | `b[17]` |  |
| screen_level | `b[18]` |  |
| door_opened | `(b[19] & 0x01)` |  |
| cooking_paused | `(b[19] & 0x02)` |  |
| cooking_state | `((b[19] >> 2) & 0x07)` |  |
| display_operation_ready | `(b[19] & 0x20)` |  |
| demo_open | `(b[19] & 0x40)` |  |
| receive_recipe_ready | `(b[19] & 0x80)` |  |
| setting_high_temperature | `(b[20] & 0x01)` |  |
| cooking_high_temperature | `(b[20] & 0x02)` |  |
| ferment_thaw_bakery_high_temperature | `(b[20] & 0x04)` |  |
| low_temp_steam_high_temperature | `(b[20] & 0x08)` |  |
| caution_high_temperature | `(b[21] & 0x01)` |  |
| caution_during_cooling | `(b[21] & 0x02)` |  |
| caution_water_supply | `(b[21] & 0x04)` |  |
| remaining_time_display | `(b[21] & 0x08)` |  |
| during_cooking_finish_change | `(b[21] & 0x10)` |  |
| remaining_time_finish_change | `(b[21] & 0x20)` |  |
| cooking_temperature_finish_change | `(b[21] & 0x40)` |  |
| remaining_time | `b[23]*256+b[22]` |  |
| operation_sound | `(b[24] & 0x01)` |  |
| completion_sound | `(b[24] & 0x02)` |  |
| alarm_sound | `(b[24] & 0x04)` |  |
| chamber_light_status_door_open | `(b[25] & 0x01)` |  |
| chamber_light_status_preheating | `(b[25] & 0x02)` |  |
| chamber_light_status_cooking | `(b[25] & 0x04)` |  |
| lcd_brightness | `b[26]` |  |
| screen_background | `b[27]` |  |

### type 0x03 / 0x0A, body id 0x21 / 0xFE

| field | bytes / formula | condition |
|---|---|---|
| error_code | `b[2]*256+b[1]` |  |
| firm | `b[3..9] (raw bytes)` |  |
| machine_name | `b[10..27] (raw bytes)` |  |
| e2prom | `b[28..1051] (raw bytes)` |  |
| e2prom_start_address | `b[1053]*256+b[1052]` |  |
| cooking_setting_data | `b[1054..1069] (raw bytes)` |  |
| time_last_start | `b[1072]*65536 +b[1071]*256+b[1070]` |  |
| oven_low_temperature_circuit | `b[1073]` |  |
| oven_high_temperature_circuit | `b[1074]` |  |
| steam_low_temperature_circuit | `b[1075]` |  |
| steam_high_temperature_circuit | `b[1076]` |  |
| panel_thermistor_data | `b[1077]` |  |
| power_supply_voltage | `b[1078]` |  |
| pc_board_operating_time | `b[1081]*65536 +b[1080]*256+b[1079]` |  |
| microwave_operating_time | `b[1084]*65536 +b[1083]*256+b[1082]` |  |
| oven_operating_time | `b[1087]*65536 +b[1086]*256+b[1085]` |  |
| steam_operating_time | `b[1090]*65536 +b[1089]*256+b[1088]` |  |
| display_operating_time | `b[1093]*65536 +b[1092]*256+b[1091]` |  |
| door_opening_count | `b[1096]*65536 +b[1095]*256+b[1094]` |  |

## Value names

- **subDataType → function_type**: `0x0`=base
- **door_opened → door_opened**: `0x1`=yes
- **cooking_paused → cooking_paused**: `0x2`=yes
- **cooking_state → cooking_state**: `0x4`=during_process, `0x7`=finished_process, `0x1`=finish_cooking, `0x3`=error_occur, `0x5`=during_process_wireless_LAN_OFF
- **display_operation_ready → display_operation_ready**: `0x20`=yes
- **demo_open → demo_open**: `0x40`=yes
- **receive_recipe_ready → receive_recipe_ready**: `0x80`=yes
- **setting_high_temperature → setting_high_temperature**: `0x1`=yes
- **cooking_high_temperature → cooking_high_temperature**: `0x2`=yes
- **ferment_thaw_bakery_high_temperature → ferment_thaw_bakery_high_temperature**: `0x4`=yes
- **low_temp_steam_high_temperature → low_temp_steam_high_temperature**: `0x8`=yes
- **caution_high_temperature → caution_high_temperature**: `0x1`=yes
- **caution_during_cooling → caution_during_cooling**: `0x2`=yes
- **caution_water_supply → caution_water_supply**: `0x4`=yes
- **remaining_time_display → remaining_time_display**: `0x8`=yes
- **during_cooking_finish_change → during_cooking_finish_change**: `0x10`=yes
- **remaining_time_finish_change → remaining_time_finish_change**: `0x20`=yes
- **cooking_temperature_finish_change → cooking_temperature_finish_change**: `0x40`=yes
- **operation_sound → operation_sound**: `0x1`=yes
- **completion_sound → completion_sound**: `0x2`=yes
- **alarm_sound → alarm_sound**: `0x4`=yes
- **chamber_light_status_door_open → chamber_light_status_door_open**: `0x1`=yes
- **chamber_light_status_preheating → chamber_light_status_preheating**: `0x2`=yes
- **chamber_light_status_cooking → chamber_light_status_cooking**: `0x4`=yes
- **screen_background → screen_background**: `0x1`=yes
- **subDataType → property_type**: `0x21`=periodic, `0xfe`=error

## Version differences (parsed fields)

| version | added | removed |
|---|---|---|
| 2 | (baseline: 55 fields) | |
| 3 | - | - |
| 4 | - | - |
| 5 | error_code_2 | - |
| 6 | finish_adjustment_memory, screen_setting | cooking_setting_data, display_operating_time, door_opening_count, e2prom, e2prom_start_address, microwave_operating_time, oven_high_temperature_circuit, oven_low_temperature_circuit, oven_operating_time, panel_thermistor_data, pc_board_operating_time, power_supply_voltage, steam_high_temperature_circuit, steam_low_temperature_circuit, steam_operating_time, time_last_start |
| 7 | cooking_setting_data, display_operating_time, door_opening_count, e2prom, e2prom_start_address, microwave_operating_time, oven_high_temperature_circuit, oven_low_temperature_circuit, oven_operating_time, panel_thermistor_data, pc_board_operating_time, power_supply_voltage, steam_high_temperature_circuit, steam_low_temperature_circuit, steam_operating_time, time_last_start | - |
| 8 | - | - |
| 9 | new_menu_announcement | - |

Field positions stay the same across versions; newer versions add fields and values and sometimes widen a bit mask. When in doubt, decode with the newest table.

