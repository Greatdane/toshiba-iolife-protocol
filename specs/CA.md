# Toshiba IoLIFE type 0xCA: Refrigerator

Unofficial; not affiliated with Toshiba Lifestyle or Midea.

**Untested on real hardware.** Everything below comes from the app's decoder tables. Corrections from owners are welcome.

Derived from the app's decoder versions 21, 22, 24, 25, 27, 28, 29, 30, 31; tables describe **version 31** (see the version table at the end).

Frames are `55 AA CC 33` UART frames sent through the IoLIFE cloud relay (see [docs/cloud-api.md](../docs/cloud-api.md)). `b[n]` is byte n of the body, after the 16-byte header; `body id` is b[0]. `type` is the frame's message type: 0x02 control, 0x03 query (replies come back as 0x8002 / 0x8003); 0x04, 0x05, 0x06 and 0x0A appear to be appliance-initiated (unconfirmed).

## Notes

- midea-local already supports Toshiba 0xCA fridges over the local network; this table may list more fields.

## Status query

- body `00` (other query body ids in the decoder: `07`, `08`)
- message type 0x0003

## Message layouts

### Base: type 0x03, body id 0x00; type 0x04, body id 0x00

| field | bytes / formula | condition |
|---|---|---|
| powerSaving | `(b[1] & 0x01)` |  |
| powerSavingOut | `((b[1] & 0x02) >> 1)` |  |
| powerLowTemp | `((b[1] & 0x04) >> 2)` |  |
| vegetableSterilization | `((b[1] & 0x08) >> 3)` |  |
| powerSavingAuto | `((b[1] & 0x10) >> 4)` |  |
| uvBlueLed | `((b[1] & 0x20) >> 5)` |  |
| powerSavingAutoPlus | `((b[1] & 0x40) >> 6)` |  |
| lowPowerCooling | `((b[1] & 0x80) >> 7)` |  |
| cooling | `b[2]` |  |
| chillingRoomTemp | `b[3]` |  |
| freezingRoomTemp | `b[4]` |  |
| iceMaking | `(b[5] & 0x0f)` |  |
| iceMakingStatus | `((b[5] & 0xf0) >> 4)` |  |
| lock | `(b[6] & 0x01)` |  |
| eco | `((b[6] & 0x02) >> 1)` |  |
| autoOpenDoor | `((b[6] & 0x04) >> 2)` |  |
| demoMode | `((b[6] & 0x08) >> 3)` |  |
| forceDefrost | `((b[6] & 0x10) >> 4)` |  |
| iceTrayCleaning | `((b[6] & 0x20) >> 5)` |  |
| settingInitialization | `((b[6] & 0x40) >> 6)` |  |
| defrostStatus | `b[7]` |  |
| chillingDoorStatus | `(b[8] & 0x01)` |  |
| freezingDoorStatus | `((b[8] & 0x02) >> 1)` |  |
| iceDoorStatus | `((b[8] & 0x04) >> 2)` |  |
| vegetableDoorStatus | `((b[8] & 0x08) >> 3)` |  |
| instantaneousPower | `(b[10] << 8) + b[9]` |  |
| dailyEnergy | `(b[12] << 8) + b[11]` |  |
| errorCode | `(b[14] << 8) + b[13]` | `(body longer than 13 bytes) && (body longer than 14 bytes); (b[13] != 0xFF) || (b[14] != 0xFF)` |
| outRoomTemp | `(b[16] << 8) + b[15]` | `(body longer than 15 bytes) && (body longer than 16 bytes)` |
| timer | `b[17]` | `body longer than 17 bytes` |

### RunningInfo: type 0x03, body id 0x03; type 0x04, body id 0x03

| field | bytes / formula | condition |
|---|---|---|
| rt_sensor | `(b[2] << 8) + b[1]` |  |
| r_sensor | `(b[4] << 8) + b[3]` |  |
| rd_sensor | `(b[6] << 8) + b[5]` |  |
| rd2_sensor | `(b[8] << 8) + b[7]` |  |
| f_sensor | `(b[10] << 8) + b[9]` |  |
| fd_sensor | `(b[12] << 8) + b[11]` |  |
| i_sensor | `(b[14] << 8) + b[13]` |  |
| rh_sensor | `(b[16] << 8) + b[15]` |  |
| comp_frequency | `b[17]` |  |
| r_fan_frequency | `b[18]` |  |
| r2_fan_frequency | `b[19]` |  |
| f_fan_frequency | `b[20]` |  |
| c_fan_frequency | `b[21]` |  |
| three_way_valve_pulse | `b[22]` |  |
| cSensor | `(b[24] << 8) + b[23]` | `body longer than 23 bytes && body longer than 24 bytes` |

### CustomSetting: type 0x03, body id 0x07; type 0x04, body id 0x07

| field | bytes / formula | condition |
|---|---|---|
| nightMode | `(b[1] & 0x03)` |  |
| autoDoorLeft | `((b[1] & 0x04) >> 2)` |  |
| autoDoorRight | `((b[1] & 0x08) >> 3)` |  |
| ceilingLightNormal | `b[2]` |  |
| doorLightNormal | `b[3]` |  |
| ceilingLightNight | `b[4]` |  |
| doorLightNight | `b[5]` |  |
| nightStartMin | `b[6]` |  |
| nightStartHour | `b[7]` |  |
| nightEndMin | `b[8]` |  |
| nightEndHour | `b[9]` |  |
| doorLeftForOpen | `b[10]` |  |
| doorLeftForPressureHigh | `b[11]` |  |
| doorLeftForPressureLow | `b[12]` |  |
| doorRightForOpen | `b[13]` |  |
| doorRightForPressureHigh | `b[14]` |  |
| doorRightForPressureLow | `b[15]` |  |
| chilledLightNormal | `b[16]` |  |
| chilledLightNight | `b[17]` |  |

### WeeklyReminder: type 0x03, body id 0x08; type 0x04, body id 0x08

| field | bytes / formula | condition |
|---|---|---|
| weeklyReminder | `b[1]` |  |
| weeklyReminderMin | `b[2]` |  |
| weeklyReminderHour | `b[3]` |  |
| sunday_1 | `b[4]` |  |
| monday_1 | `b[5]` |  |
| tuesday_1 | `b[6]` |  |
| wednesday_1 | `b[7]` |  |
| thursday_1 | `b[8]` |  |
| friday_1 | `b[9]` |  |
| saturday_1 | `b[10]` |  |
| sunday_2 | `b[11]` |  |
| monday_2 | `b[12]` |  |
| tuesday_2 | `b[13]` |  |
| wednesday_2 | `b[14]` |  |
| thursday_2 | `b[15]` |  |
| friday_2 | `b[16]` |  |
| saturday_2 | `b[17]` |  |

### DoorInfo: type 0x03, body id 0x22; type 0x04, body id 0x22

| field | bytes / formula | condition |
|---|---|---|
| chillingDoorStatus | `(b[1] & 0x01)` |  |
| vegetableDoorStatus | `((b[1] & 0x02) >> 1)` |  |
| iceDoorStatus | `((b[1] & 0x04) >> 2)` |  |
| freezingUpStatus | `((b[1] & 0x08) >> 3)` |  |
| freezingDownStatus | `((b[1] & 0x10) >> 4)` |  |
| chillingRoomTempThan12 | `(b[2] & 0x01)` |  |
| freezingRoomTempThan10 | `((b[2] & 0x02) >> 1)` |  |

### Exception: type 0x03, body id 0xFE; type 0x03, body id 0x21; type 0x0A, body id 0xFE; type 0x0A, body id 0x21

| field | bytes / formula | condition |
|---|---|---|
| errorCode | `b[2] * 256 + b[1]` |  |
| errorMin | `b[3]` |  |
| errorHour | `b[4]` |  |
| errorDay | `b[5]` |  |
| errorMonth | `b[6]` |  |
| errorTimes | `(b[8] << 8) + b[7]` |  |

### type 0x02, body id 0x00

| field | bytes / formula | condition |
|---|---|---|
| powerSaving | `(b[1] & 0x01)` |  |
| powerSavingOut | `((b[1] & 0x02) >> 1)` |  |
| powerLowTemp | `((b[1] & 0x04) >> 2)` |  |
| vegetableSterilization | `((b[1] & 0x08) >> 3)` |  |
| powerSavingAuto | `((b[1] & 0x10) >> 4)` |  |
| uvBlueLed | `((b[1] & 0x20) >> 5)` |  |
| powerSavingAutoPlus | `((b[1] & 0x40) >> 6)` |  |
| lowPowerCooling | `((b[1] & 0x80) >> 7)` |  |
| cooling | `b[2]` |  |
| chillingRoomTemp | `b[3]` |  |
| freezingRoomTemp | `b[4]` |  |
| iceMaking | `(b[5] & 0x0f)` |  |
| iceMakingStatus | `((b[5] & 0xf0) >> 4)` |  |
| lock | `(b[6] & 0x01)` |  |
| eco | `((b[6] & 0x02) >> 1)` |  |
| autoOpenDoor | `((b[6] & 0x04) >> 2)` |  |
| demoMode | `((b[6] & 0x08) >> 3)` |  |
| forceDefrost | `((b[6] & 0x10) >> 4)` |  |
| iceTrayCleaning | `((b[6] & 0x20) >> 5)` |  |
| settingInitialization | `((b[6] & 0x40) >> 6)` |  |
| errorCode | `(b[14] << 8) + b[13]` | `body longer than 13 bytes && body longer than 14 bytes; b[13]!=0xFF || b[14]!=0xFF` |
| outRoomTemp | `(b[16] << 8) + b[15]` | `body longer than 15 bytes && body longer than 16 bytes` |
| timer | `b[17]` | `body longer than 17 bytes` |

### type 0x02, body id 0x01

| field | bytes / formula | condition |
|---|---|---|
| timeMin | `b[1]` |  |
| timeHour | `b[2]` |  |
| timeDay | `b[3]` |  |
| timeMonth | `b[4]` |  |
| timeYear | `(b[6] << 8)+ b[5]` |  |

### type 0x02, body id 0x02

| field | bytes / formula | condition |
|---|---|---|
| cameraShooting | `(b[1] & 0x01)` |  |

### type 0x02, body id 0x06

| field | bytes / formula | condition |
|---|---|---|
| auto_status_set | `b[1]` |  |

### type 0x03, body id 0x01

Same layout as **type 0x02, body id 0x01**.

### type 0x03, body id 0x02

Same layout as **type 0x02, body id 0x02**.

### type 0x04, body id 0x05

| field | bytes / formula | condition |
|---|---|---|
| has_data_one_hour | `(b[1] & 0x01)` |  |
| has_data_two_hours | `((b[1] & 0x02) >> 1)` |  |
| status_current | `b[2]` |  |
| status_one_hour | `b[3]` |  |
| status_two_hours | `b[4]` |  |
| r_avarage | `signed16(b[6] << 8 | b[5])` |  |
| r_avarage_one_hour | `signed16(b[8] << 8 | b[7])` |  |
| r_avarage_two_hours | `signed16(b[10] << 8 | b[9])` |  |
| f_avarage | `signed16(b[12] << 8 | b[11])` |  |
| f_avarage_one_hour | `signed16(b[14] << 8 | b[13])` |  |
| f_avarage_two_hours | `signed16(b[16] << 8 | b[15])` |  |
| pulldown_current | `(b[17] & 0x01)` |  |
| pulldown_one_hour | `((b[17] & 0x02) >> 1)` |  |
| pulldown_two_hours | `((b[17] & 0x04) >> 2)` |  |
| defrost_current | `((b[17] & 0x08) >> 3)` |  |
| defrost_one_hour | `((b[17] & 0x10) >> 4)` |  |
| defrost_two_hours | `((b[17] & 0x20) >> 5)` |  |

### type 0x05, body id 0x20

| field | bytes / formula | condition |
|---|---|---|
| completionNoticeOne | `b[1]` |  |
| notice | `b[2]` |  |

## Value names

- **functionType → function_type**: `0x0`=base, `0x1`=time, `0x2`=camera, `0x5`=auto_power_saving_info, `0x21`=periodic, `0x20`=complete_notice, `0xfe`=exception, `0x22`=door_info
- **powerSaving → power_saving**: `0x1`=on, `0x0`=off
- **powerSavingOut → power_saving_out**: `0x1`=on, `0x0`=off
- **powerLowTemp → power_low_temp**: `0x1`=on, `0x0`=off
- **vegetableSterilization → vegetable_sterilization**: `0x1`=on, `0x0`=off
- **powerSavingAuto → power_saving_auto**: `0x1`=on, `0x0`=off
- **powerSavingAutoPlus → power_saving_auto_plus**: `0x1`=on, `0x0`=off
- **lowPowerCooling → low_power_cooling**: `0x1`=on, `0x0`=off
- **cooling → cooling**: `0x0`=normal, `0x1`=quick_freezing, `0x2`=vegetables, `0x3`=vegetables_drying, `0x4`=chilled, `0x5`=thawing, `0x6`=rough_heat_removal, `0x7`=cool_cooking, `0x8`=timer, `0x9`=frozen_rice
- **iceMaking → ice_making**: `0x0`=normal, `0x1`=quick, `0x2`=off
- **iceMakingStatus → ice_making_status**: `0x0`=running, `0x1`=water_shortage, `0x2`=ice_full, `0x3`=stop
- **functionType → functionType**: `0x3`=running_info
- **status_current → status_current**: `0x0`=normal, `0x1`=eco_auto, `0x2`=precool, `0x3`=auto_saving_off
- **status_one_hour → status_one_hour**: `0x0`=normal, `0x1`=eco_auto, `0x2`=precool, `0x3`=auto_saving_off
- **status_two_hours → status_two_hours**: `0x0`=normal, `0x1`=eco_auto, `0x2`=precool, `0x3`=auto_saving_off
- **auto_status_set → auto_status_set**: `0x0`=normal, `0x1`=eco_auto, `0x2`=precool
- **defrostStatus & 0x01 → defrost_status_moisture**: `0x01`=on
- **defrostStatus & 0x02 → defrost_status_precool**: `0x02`=on
- **defrostStatus & 0x04 → defrost_status_defrost**: `0x04`=on
- **completionNoticeOne & 0x80 → completion_notice_one**: `0x80`=ice_making_normal
- **notice & 0x01 → completion_notice_one**: `0x01`=out_of_water
- **completionNoticeOne & 0x01 → completion_notice_one**: `0x01`=quick_freezing
- **notice & 0x02 → completion_notice_one**: `0x02`=rough_heat_removal
- **notice & 0x04 → completion_notice_one**: `0x04`=cool_cooking
- **notice & 0x08 → completion_notice_one**: `0x08`=timer
- **completionNoticeOne & 0x02 → completion_notice_one**: `0x02`=vegetables
- **completionNoticeOne & 0x04 → completion_notice_one**: `0x04`=vegetables_drying
- **completionNoticeOne & 0x08 → completion_notice_one**: `0x08`=hot_things
- **completionNoticeOne & 0x10 → completion_notice_one**: `0x10`=thawing
- **completionNoticeOne & 0x20 → completion_notice_one**: `0x20`=thawing_thirty
- **completionNoticeOne & 0x40 → completion_notice_one**: `0x40`=ice_making

## Version differences (parsed fields)

| version | added | removed |
|---|---|---|
| 21 | (baseline: 74 fields) | |
| 22 | - | - |
| 24 | autoDoorLeft, autoDoorRight, ceilingLightNight, ceilingLightNormal, doorLeftForOpen, doorLeftForPressureHigh, doorLeftForPressureLow, doorLightNight, doorLightNormal, doorRightForOpen, doorRightForPressureHigh, doorRightForPressureLow, friday_1, friday_2, iceTrayCleaning, monday_1, monday_2, nightEndHour, nightEndMin, nightMode, nightStartHour, nightStartMin, saturday_1, saturday_2, settingInitialization, sunday_1, sunday_2, thursday_1, thursday_2, timer, tuesday_1, tuesday_2, uvBlueLed, wednesday_1, wednesday_2, weeklyReminder, weeklyReminderHour, weeklyReminderMin | - |
| 25 | - | - |
| 27 | - | - |
| 28 | - | - |
| 29 | lowPowerCooling, powerSavingAutoPlus | - |
| 30 | - | - |
| 31 | chilledLightNight, chilledLightNormal | - |

Field positions stay the same across versions; newer versions add fields and values and sometimes widen a bit mask. When in doubt, decode with the newest table.

