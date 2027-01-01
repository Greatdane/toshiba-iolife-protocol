# Toshiba IoLIFE type 0xDB: Front-load (drum) washer-dryer

Unofficial; not affiliated with Toshiba Lifestyle or Midea.

**Tested on two models: my TW-127XP4L(W) (pluginType 0xDB24) and an owner's TW-127XP2R(W), December 2026.** Status reads work over the cloud relay, and the fields that changed during real wash, drying and tub clean cycles (state b[19] including paused and tub clean, stages b[18], mode, course, remaining time, finish time, clock, the recalculating flag, door open) matched the app and the machine. All other fields and values are from the decoder tables and unconfirmed. Guide with the observed cycle: [docs/washer-0xDB.md](../docs/washer-0xDB.md).

Derived from the app's decoder versions 24, 25, 26, 27, 29, 30, 33, 34; tables describe **version 34** (see the version table at the end).

Frames are `55 AA CC 33` UART frames sent through the IoLIFE cloud relay (see [docs/cloud-api.md](../docs/cloud-api.md)). `b[n]` is byte n of the body, after the 16-byte header; `body id` is b[0]. `type` is the frame's message type: 0x02 control, 0x03 query (replies come back as 0x8002 / 0x8003); 0x04, 0x05, 0x06 and 0x0A appear to be appliance-initiated (unconfirmed).

## Notes

- The app derives the displayed state from `processDetail` (b[19]); see the guide for the labels. `machineStatus` (b[22]) read 0x50 throughout on the tested washer.
- Washer off: no reply; the cloud returns errorCode 1307.
- Body id `0xFE` (information frame) also carries, not expanded below: firmware version b[9..15], machine name b[16..33] and a 1025-byte EEPROM dump b[34..1058]; the listed fields continue from b[1060].
- `inventoryUsageType`: 0x2 = softener, any other value = detergent.

## Status query

- body `00`
- message type 0x0003

## Message layouts

### type 0x02 / 0x03, body id 0x00

| field | bytes / formula | condition |
|---|---|---|
| command | `b[1]` |  |
| mode | `b[2]` |  |
| program | `b[3]` |  |
| reservationMin | `b[4]` |  |
| reservationHour | `b[5]` |  |
| timeSec | `b[6]` |  |
| timeMin | `b[7]` |  |
| timeHour | `b[8]` |  |
| washTime | `b[9]` |  |
| rinsePour | `b[10]` |  |
| dehydrationTime | `b[11]` |  |
| dry | `b[12]` |  |
| washRinse | `(b[13] & 0x07)` |  |
| ufb | `(b[13] & 0x80)` |  |
| temperature | `b[14]` |  |
| lock | `(b[15] & 0x01)` |  |
| tubAutoClean | `(b[15] & 0x02)` |  |
| buzzer | `(b[15] & 0x04)` |  |
| rinseMode | `(b[15] & 0x08)` |  |
| lowNoise | `(b[15] & 0x10)` |  |
| energySaving | `(b[15] & 0x20)` |  |
| hotWaterFifteen | `(b[15] & 0x40)` |  |
| dryFinishAdjust | `(b[16] & 0x07)` |  |
| spinRotateAdjust | `((b[16] >> 3) & 0x03)` |  |
| fungusProtect | `(b[16] & 0x20)` |  |
| drainBubbleProtect | `(b[16] & 0x40)` |  |
| defaultDry | `(b[17] & 0x03)` |  |
| moisturizedFineFinish | `(b[17] & 0x40)` |  |
| processInfo | `b[18]` |  |
| processDetail | `b[19]` |  |
| error | `(b[21] << 8) + b[20]` |  |
| machineStatus | `b[22]` |  |
| remainTime | `b[26]*16777216 + b[25]*65536 + b[24]*256 + b[23]` |  |
| doorOpen | `(b[27] & 0x01)` |  |
| remainTimeAdjust | `(b[27] & 0x02)` |  |
| drainFilterClean | `(b[27] & 0x04)` |  |
| tubHighHot | `(b[27] & 0x08)` |  |
| waterHighTemperature | `(b[27] & 0x10)` |  |
| tubWaterExist | `(b[27] & 0x20)` |  |
| overCapacity | `(b[27] & 0x40)` |  |
| drainFilterCare | `(b[28] & 0x01)` |  |
| dryFilterClean | `(b[28] & 0x02)` |  |
| appCourseNumber | `((b[28] >> 2) & 0x0f)` |  |
| reservationMode | `b[29]` |  |
| operationWashTime | `b[30]` |  |
| operationWashRinseTimes | `b[31]` |  |
| operationWashSpinTime | `b[32]` |  |
| operationWashDryerTime | `b[33]` |  |
| operationWashDryerRinseTimes | `b[34]` |  |
| operationWashDryerSpinTime | `b[35]` |  |
| operationWashDryerDrySet | `b[36]` |  |
| operationDryerDrySet | `b[37]` |  |
| detergentRemain | `(b[38] & 0x0F)` |  |
| detergentRemainExplanation | `((b[38] >> 4) & 0x07)` |  |
| detergentSetting | `(b[38] >> 7)` |  |
| softnerRemain | `(b[39] & 0x0F)` |  |
| softnerRemainExplanation | `((b[39] >> 4) & 0x07)` |  |
| softnerSetting | `(b[39] >> 7)` |  |
| detergentName | `b[40]` |  |
| softnerName | `b[41]` |  |
| detergentMeasure | `b[42]` |  |
| softnerMeasure | `b[43]` |  |
| beginProcess | `b[44]` |  |
| reservationTimeEarliestHour | `((b[45] >> 3) & 0x1F)` |  |
| reservationTimeEarliestMin | `(b[45] & 0x07)` |  |
| reservationTimeLatestHour | `((b[46] >> 3) & 0x1F)` |  |
| reservationTimeLatestMin | `(b[46] & 0x07)` |  |

### type 0x03 / 0x06, body id 0xFE

| field | bytes / formula | condition |
|---|---|---|
| errorCode | `(b[2] << 8) + b[1]` |  |
| errorMin | `b[3]` |  |
| errorHour | `b[4]` |  |
| errorDay | `b[5]` |  |
| errorMonth | `b[6]` |  |
| errorYear | `(b[8] << 8) + b[7]` |  |
| firm | `b[9..15] (raw bytes)` |  |
| machineName | `b[16..33] (raw bytes)` |  |
| e2prom | `b[34..1058] (raw bytes)` |  |
| reservationHour | `b[1060]` |  |
| reservationMin | `b[1061]` |  |
| dryClothWeight | `b[1062]` |  |
| wetClothWeight | `b[1063]` |  |
| operationStartTimeHour | `b[1064]` |  |
| operationStartTimeMin | `b[1065]` |  |
| operationEndTimeHour | `b[1066]` |  |
| operationEndTimeMin | `b[1067]` |  |
| remainTimeHour | `b[1068]` |  |
| remainTimeMin | `b[1069]` |  |
| operationTimeHour | `b[1070]` |  |
| operationTimeMin | `b[1071]` |  |
| presenceDetergent | `b[1072]` |  |

### type 0x04, body id 0x00

Same layout as **type 0x02 / 0x03, body id 0x00**.

### type 0x06, body id 0x20

| field | bytes / formula | condition |
|---|---|---|
| mode | `b[1]` |  |
| program | `b[2]` |  |
| washTime | `b[3]` |  |
| rinsePour | `b[4]` |  |
| dehydrationTime | `b[5]` |  |
| dry | `b[6]` |  |
| temperature | `b[7]` |  |
| washRinse | `(b[8] & 0x07)` |  |
| ufb | `(b[8] & 0x80)` |  |
| courseConfirmNumber | `b[9]` |  |

### type 0x02 / 0x04 / 0x05, body id 0x10

| field | bytes / formula | condition |
|---|---|---|
| response_status | `b[1]` |  |
| last_app_course_number | `b[2]` |  |
| wash_course_one_program | `b[11]` |  |
| wash_course_one_wash_time | `b[12]` |  |
| wash_course_one_rinse_pour | `b[13]` |  |
| wash_course_one_dehydration_time | `b[14]` |  |
| wash_course_one_dry | `b[15]` |  |
| wash_course_one_temperature | `b[16]` |  |
| wash_course_one_wash_rinse | `(b[17] & 0x07)` |  |
| wash_course_one_ufb | `(b[17] & 0x80)` |  |
| wash_course_one_base_program | `b[18]` |  |
| wash_course_two_program | `b[21]` |  |
| wash_course_two_wash_time | `b[22]` |  |
| wash_course_two_rinse_pour | `b[23]` |  |
| wash_course_two_dehydration_time | `b[24]` |  |
| wash_course_two_dry | `b[25]` |  |
| wash_course_two_temperature | `b[26]` |  |
| wash_course_two_wash_rinse | `(b[27] & 0x07)` |  |
| wash_course_two_ufb | `(b[27] & 0x80)` |  |
| wash_course_two_base_program | `b[28]` |  |
| wash_course_three_program | `b[31]` |  |
| wash_course_three_wash_time | `b[32]` |  |
| wash_course_three_rinse_pour | `b[33]` |  |
| wash_course_three_dehydration_time | `b[34]` |  |
| wash_course_three_dry | `b[35]` |  |
| wash_course_three_temperature | `b[36]` |  |
| wash_course_three_wash_rinse | `(b[37] & 0x07)` |  |
| wash_course_three_ufb | `(b[37] & 0x80)` |  |
| wash_course_three_base_program | `b[38]` |  |
| wash_dry_course_one_program | `b[41]` |  |
| wash_dry_course_one_wash_time | `b[42]` |  |
| wash_dry_course_one_rinse_pour | `b[43]` |  |
| wash_dry_course_one_dehydration_time | `b[44]` |  |
| wash_dry_course_one_dry | `b[45]` |  |
| wash_dry_course_one_temperature | `b[46]` |  |
| wash_dry_course_one_wash_rinse | `(b[47] & 0x07)` |  |
| wash_dry_course_one_ufb | `(b[47] & 0x80)` |  |
| wash_dry_course_one_base_program | `b[48]` |  |
| wash_dry_course_two_program | `b[51]` |  |
| wash_dry_course_two_wash_time | `b[52]` |  |
| wash_dry_course_two_rinse_pour | `b[53]` |  |
| wash_dry_course_two_dehydration_time | `b[54]` |  |
| wash_dry_course_two_dry | `b[55]` |  |
| wash_dry_course_two_temperature | `b[56]` |  |
| wash_dry_course_two_wash_rinse | `(b[57] & 0x07)` |  |
| wash_dry_course_two_ufb | `(b[57] & 0x80)` |  |
| wash_dry_course_two_base_program | `b[58]` |  |
| wash_dry_course_three_program | `b[61]` |  |
| wash_dry_course_three_wash_time | `b[62]` |  |
| wash_dry_course_three_rinse_pour | `b[63]` |  |
| wash_dry_course_three_dehydration_time | `b[64]` |  |
| wash_dry_course_three_dry | `b[65]` |  |
| wash_dry_course_three_temperature | `b[66]` |  |
| wash_dry_course_three_wash_rinse | `(b[67] & 0x07)` |  |
| wash_dry_course_three_ufb | `(b[67] & 0x80)` |  |
| wash_dry_course_three_base_program | `b[68]` |  |

### type 0x05, body id 0x30

| field | bytes / formula | condition |
|---|---|---|
| inventoryUsageType | `b[1]` |  |
| inventoryUsageAmount | `b[2]` |  |
| inventoryUsageAccumulatedAmount | `(b[3] << 8) + b[4]` |  |

## Value names

- **subDataType → function_type**: `0x0`=base, `0x20`=app_course_confirm, `0x10`=app_course_receive, `0x30`=inventory_usage
- **command → command**: `0x1`=temporary_stop, `0x2`=reservation_fix, `0x3`=reservation_cancel, `0x4`=reservation_start, `0x5`=reservation_set, `0x6`=finish, `0x7`=auto_dispenser_setting_change
- **mode → mode**: `0x0`=none, `0x1`=wash_dry, `0x2`=wash, `0x3`=dry, `0x4`=clean_care, `0x5`=care
- **program → program**: `0x0`=none, `0x1`=standard, `0x2`=tub_clean, `0x3`=fast, `0x4`=careful, `0x5`=sixty_wash, `0x6`=blanket, `0x7`=delicate, `0x8`=tub_clean_dry, `0x9`=memory, `0xa`=sterilization, `0xb`=mute, `0xc`=soft, `0xd`=delicate_dryer, `0xe`=soak, `0xf`=odor_eliminating, `0x10`=empty, `0x11`=degerm, `0x12`=auto_care, `0x13`=auto_twice_wash, `0x14`=prewash_plus, `0x15`=uv_wash_and_dry, `0x16`=uv_dry_with_rotation, `0x17`=uv_dry_without_rotation, `0x18`=forty_five_wash, `0x1c`=fragrant_and_delicate, `0x1d`=tick_extermination, `0x1e`=pollen, `0x21`=app_course_1, `0x22`=app_course_2, `0x23`=app_course_3, `0x24`=app_course, `0x25`=uv_wash, `0x26`=uv_without_rotation, `0x27`=uv_with_rotation, `0x28`=uv_deodorize_without_rotation, `0x29`=uv_deodorize_with_rotation, `0x30`=60_tub_clean, `0x32`=tub_clean_wash_dry, `0x36`=tub_clean_2, `0x37`=tub_clean_tub_dry, `0x38`=tub_dry, `0x3a`=wrinkle_care, `0x3b`=60_tub_clean_2, `0x3f`=sixty_hot_water, `0x51`=sheets, `0x52`=lace_curtain, `0x53`=towel, `0x54`=fleece, `0x55`=school_uniform_or_washable, `0x56`=slacks_skirt, `0x57`=jeans, `0x58`=cap, `0x59`=down_jacket, `0x5a`=bet_putt, `0x5b`=functional_underwear, `0x5c`=reusable_bag, `0x5d`=duvet, `0x5e`=t_shirt_recovery, `0x5f`=sports_wear, `0x81`=light_dirt, `0x82`=wash_thoroughly_and_rinse, `0x83`=quick_wash_and_dry, `0x84`=yellowing_off, `0x85`=disinfection_clothing, `0x86`=keep_water_temperature, `0x87`=prewash, `0x88`=tick_care, `0x8a`=fragrant_and_delicate_2, `0x91`=super_concentrated_soak, `0x92`=no_rinse_and_delicate, `0x93`=t_shirt_recovery_pro, `0xa0`=customize
- **washRinse → wash_rinse**: `0x0`=none, `0x1`=wash, `0x2`=wash_to_rinse, `0x3`=rinse, `0x7`=hidden
- **ufb → ufb**: `0x0`=off, `0x80`=on
- **lock → lock**: `0x1`=on, `0x0`=off
- **tubAutoClean → tub_auto_clean**: `0x2`=on, `0x0`=off
- **buzzer → buzzer**: `0x4`=on, `0x0`=off
- **rinseMode → rinse_mode**: `0x8`=on, `0x0`=off
- **lowNoise → low_noise**: `0x10`=on, `0x0`=off
- **energySaving → energy_saving**: `0x20`=on, `0x0`=off
- **hotWaterFifteen → hot_water_fifteen**: `0x40`=on, `0x0`=off
- **fungusProtect → fungus_protect**: `0x20`=on, `0x0`=off
- **drainBubbleProtect → drain_bubble_protect**: `0x40`=on, `0x0`=off
- **defaultDry → default_dry**: `0x1`=speed, `0x0`=energy_saving, `0x2`=power_saving
- **moisturizedFineFinish → moisturized_fine_finish**: `0x40`=on, `0x0`=off
- **machineStatus → machine_status**: `0x0`=power_off, `0x1`=power_on, `0x2`=running, `0x3`=pause, `0x4`=finish, `0x50`=pop_up
- **detergentSetting → detergent_setting**: `0x1`=on
- **softnerSetting → softner_setting**: `0x1`=on
- **inventoryUsageType → inventory_usage_type**: `0x2`=softener
- **processInfo & 0x02 → process_info_wash**: `0x02`=yes
- **processInfo & 0x04 → process_info_rinse**: `0x04`=yes
- **processInfo & 0x08 → process_info_spin**: `0x08`=yes
- **processInfo & 0x10 → process_info_dry**: `0x10`=yes
- **processInfo & 0x20 → process_info_soft_keep**: `0x20`=yes
- **beginProcess & 0x02 → begin_process_wash**: `0x02`=yes
- **beginProcess & 0x04 → begin_process_rinse**: `0x04`=yes
- **beginProcess & 0x08 → begin_process_spin**: `0x08`=yes
- **beginProcess & 0x10 → begin_process_dry**: `0x10`=yes
- **beginProcess & 0x20 → begin_process_soft_keep**: `0x20`=yes

## Version differences (parsed fields)

| version | added | removed |
|---|---|---|
| 24 | (baseline: 140 fields) | |
| 25 | inventoryUsageAccumulatedAmount, inventoryUsageAmount, inventoryUsageType | - |
| 26 | - | - |
| 27 | lowNoise | dehydrationThousand |
| 29 | detergentSetting, softnerSetting | - |
| 30 | last_app_course_number | - |
| 33 | moisturizedFineFinish | - |
| 34 | - | - |

Field positions stay the same across versions; newer versions add fields and values and sometimes widen a bit mask. When in doubt, decode with the newest table.

