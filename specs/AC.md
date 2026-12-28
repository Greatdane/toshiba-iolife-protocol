# Toshiba IoLIFE type 0xAC: Air conditioner

Unofficial; not affiliated with Toshiba Lifestyle or Midea.

The base status layout (body id `0xC0`) matches the table that [meitetu/Custom_Iolife_controller](https://github.com/meitetu/Custom_Iolife_controller) tested on a RAS-G221E8P: power b[1] bit 0, mode b[2] high nibble, fan b[3], target b[4]/2, humidity b[10], swing b[11], indoor b[13], outdoor b[14], eco/purifier b[16]. We have not tested an AC ourselves.

Derived from the app's decoder versions 24, 26, 28, 29, 30, 31, 32, 33; tables describe **version 33** (see the version table at the end).

Frames are `55 AA CC 33` UART frames sent through the IoLIFE cloud relay (see [docs/cloud-api.md](../docs/cloud-api.md)). `b[n]` is byte n of the body, after the 16-byte header; `body id` is b[0]. `type` is the frame's message type: 0x02 control, 0x03 query (replies come back as 0x8002 / 0x8003); 0x04, 0x05, 0x06 and 0x0A appear to be appliance-initiated (unconfirmed).

## Notes

- The full-state reply is body id `0xC0` (`0xD0` in notifications). Body ids `0xB0`/`0xB1` carry a list of properties: b[1] = number of properties, then entries of `id (2 bytes) | result (1) | length (1) | value...`. In those tables `value[n]` is the n-th value byte of the entry with the given property id (id written low byte first). Body id `0xB5` entries have no result byte: `id (2) | length (1) | value...`.
- Status query used by meitetu: body `41 81 00 FF`, 16 × `00`, a random byte, then CRC-8/854; message type 0x0003.
- `int(x)` / `frac(x)`: integer and fractional part (the target temperature is sent in half degrees).

## Message layouts

### type 0x02 body id 0xC0 or type 0x03 body id 0xC0 or type 0x05 body id 0xD0

| field | bytes / formula | condition |
|---|---|---|
| powerValue | `(b[1] & 0x01)` |  |
| modeValue | `((b[2] & 0xF0) >> 4)` |  |
| modeRealValue | `(b[2] & 0x0F)` |  |
| temperature | `int((b[4] & 0x7F) / 2)` |  |
| smallTemperature | `frac((b[4] & 0x7F) / 2)` |  |
| fanspeedValue | `(b[3] & 0x7F)` |  |
| closeTime | `(b[7] & 0x7F) * 60 + b[8]` |  |
| openTime | `(b[5] & 0x7F) * 60 + b[6]` |  |
| humidityValue | `b[9]` |  |
| humidityNowValue | `b[10]` |  |
| swingLRValue | `(b[11] & 0x0F)` |  |
| swingUDValue | `((b[11] & 0xF0) >> 4)` |  |
| rateSelectValue | `b[12]` |  |
| indoorTemperatureValue | `(b[13] - 50) / 2 + 0.1 * (b[15] & 0x0F)` | `(b[13] != 0xFF)` |
| outdoorTemperatureValue | `(b[14] - 50) / 2 + 0.1 * ((b[15] & 0xF0) >> 4)` | `(b[14] != 0xFF)` |
| ecoValue | `(b[16] & 0x01)` |  |
| purifierValue | `((b[16] & 0x02) >> 1)` |  |
| dryValue | `((b[16] & 0x04) >> 2)` |  |
| coolHot | `((b[16] & 0x08) >> 3)` |  |
| cleanManualValue | `((b[16] & 0x10) >> 4)` |  |
| cleanAutoValue | `((b[16] & 0x20) >> 5)` |  |
| ai_study_control | `((b[16] & 0x40) >> 6)` |  |
| filter_clean | `((b[16] & 0x80) >> 7)` |  |
| highMonitorValue | `((b[17] & 0x10) >> 4)` |  |
| highMonitorStatusValue | `(b[17] & 0x0F)` |  |
| filterFullValue | `((b[17] & 0x20) >> 5)` |  |
| noWindSenseValue | `(b[18] & 0x0F)` |  |
| circle_fan | `((b[18] & 0x10) >> 4)` |  |
| eco_power_saving | `((b[18] & 0x20) >> 5)` |  |
| windDeflectorAngleUdValue | `b[19]` |  |
| windDeflectorAngleLrValue | `b[20]` |  |
| energySaveValue | `(b[21] & 0x01)` |  |
| dehumidifyValue | `((b[21] & 0x0E) >> 1)` |  |
| comfortAirflowValue | `((b[21] & 0x10) >> 4)` |  |
| dashHeatingValue | `((b[21] & 0x20) >> 5)` |  |
| timerDailyValue | `((b[21] & 0x40) >> 6)` |  |
| timerRemoteValue | `((b[21] & 0x80) >> 7)` |  |
| errorCode | `b[23]` |  |
| quick_mode | `(b[24] & 0x01)` |  |
| air_monitor_status | `((b[24] & 0x06) >> 1)` |  |
| air_monitor_switch | `((b[24] & 0x08) >> 3)` |  |
| new_no_wind_sense | `((b[24] & 0x30) >> 4)` |  |
| area | `((b[24] & 0xC0) >> 6)` |  |
| radar_area_c_3 | `(b[25] & 0x01)` |  |
| radar_status | `((b[25] & 0x02) >> 1)` |  |
| wind_radar | `((b[25] & 0x0C) >> 2)` |  |
| defrost | `((b[25] & 0x10) >> 4)` |  |
| way_out | `((b[25] & 0x20) >> 5)` |  |
| air_clean_status | `((b[25] & 0x40) >> 6)` |  |
| air_clean_switch | `((b[25] & 0x80) >> 7)` |  |
| radar_area_a_1 | `(b[26] & 0x01)` |  |
| radar_area_a_2 | `((b[26] & 0x02) >> 1)` |  |
| radar_area_a_3 | `((b[26] & 0x04) >> 2)` |  |
| radar_area_b_1 | `((b[26] & 0x08) >> 3)` |  |
| radar_area_b_2 | `((b[26] & 0x10) >> 4)` |  |
| radar_area_b_3 | `((b[26] & 0x20) >> 5)` |  |
| radar_area_c_1 | `((b[26] & 0x40) >> 6)` |  |
| radar_area_c_2 | `((b[26] & 0x80) >> 7)` |  |
| uvc_set | `(b[27] & 0x01)` |  |
| weak_cool | `((b[27] & 0x02) >> 1)` |  |
| high_temperature_wind | `((b[27] & 0x04) >> 2)` |  |
| manual_defrost | `((b[27] & 0x08) >> 3)` |  |
| preheat_setting | `((b[27] & 0x10) >> 4)` |  |
| preheat_working | `((b[27] & 0x20) >> 5)` |  |
| swing_louver_remove | `((b[27] & 0x40) >> 6)` |  |
| ai_eco | `((b[27] & 0x80) >> 7)` |  |

### type 0x04 body id 0xA1

| field | bytes / formula | condition |
|---|---|---|
| errorCode | `b[23]` |  |
| indoorTemperatureValue | `(b[13]-50)/2` | `(b[13]!=0x00 && b[13]!=0xff)` |
| smallIndoorTemperatureValue | `(b[18] & 0xF)` | `(b[13]!=0x00 && b[13]!=0xff)` |
| outdoorTemperatureValue | `(b[14]-50)/2` | `(b[14]!=0x00 && b[14]!=0xff)` |
| smallOutdoorTemperatureValue | `(b[18] >> 4)` | `(b[14]!=0x00 && b[14]!=0xff)` |

### type 0x04 body id 0xA0

| field | bytes / formula | condition |
|---|---|---|
| total_elec | `(b[81] * 16777216 + b[82] * 65536 + b[83] * 256 + b[84]) / 100` |  |
| real_time_power | `(b[85] * 65536 + b[86] * 256 + b[87]) / 100` |  |

### type 0x02 body id 0xB0 or type 0x03 body id 0xB1

| field | bytes / formula | condition |
|---|---|---|
| (number of properties) | `b[1]` |  |
| powerValue | `value[0]` | `property 0x01 0x00` |
| modeValue | `value[0]` | `property 0x02 0x00` |
| modeValue | `value[0]` | `property 0x78 0x00` |
| temperature | `int(value[0] / 2)` | `property 0x03 0x00` |
| temperature | `int(value[1] / 2)` | `property 0x78 0x00` |
| smallTemperature | `frac(value[0] / 2)` | `property 0x03 0x00` |
| smallTemperature | `frac(value[1] / 2)` | `property 0x78 0x00` |
| indoorTemperatureValue | `value[0] + 0.1 * value[1]` | `property 0x04 0x00` |
| outdoorTemperatureValue | `value[0] + 0.1 * value[1]` | `property 0x05 0x00` |
| fanspeedValue | `value[0]` | `property 0x06 0x00` |
| fanspeedValue | `value[2]` | `property 0x78 0x00` |
| fanspeedRealValue | `value[0]` | `property 0x07 0x00` |
| swingUDValue | `value[0]` | `property 0x08 0x00` |
| swingUDValue | `value[8]` | `property 0x78 0x00` |
| swingLRValue | `value[0]` | `property 0x09 0x00` |
| swingLRValue | `value[9]` | `property 0x78 0x00` |
| windDeflectorAngleUdValue | `value[0]` | `property 0x0A 0x00` |
| windDeflectorAngleUdValue | `value[4]` | `property 0x78 0x00` |
| windDeflectorAngleLrValue | `value[1]` | `property 0x0A 0x00` |
| windDeflectorAngleLrValue | `value[5]` | `property 0x78 0x00` |
| openTimerSwitch | `value[0]` | `property 0x0B 0x00` |
| openTime | `value[1] * 60 + value[2]` | `property 0x0B 0x00` |
| closeTimerSwitch | `value[0]` | `property 0x0C 0x00` |
| closeTime | `value[1] * 60 + value[2]` | `property 0x0C 0x00` |
| openTimerSwitchSpecific | `value[0]` | `property 0x53 0x00` |
| openTimeSpecific | `value[1] * 60 + value[2]` | `property 0x53 0x00` |
| closeTimerSwitchSpecific | `value[0]` | `property 0x54 0x00` |
| closeTimeSpecific | `value[1] * 60 + value[2]` | `property 0x54 0x00` |
| ecoValue | `value[0]` | `property 0x0D 0x00` |
| purifierValue | `value[0]` | `property 0x0E 0x00` |
| dryValue | `value[0]` | `property 0x10 0x00` |
| humidityValue | `value[0]` | `property 0x14 0x00` |
| humidityNowValue | `value[0]` | `property 0x15 0x00` |
| screenDisplayValue | `value[0]` | `property 0x17 0x00` |
| noWindSenseValue | `value[0]` | `property 0x18 0x00` |
| noWindSenseValue | `value[7]` | `property 0x78 0x00` |
| buzzerValue | `value[0]` | `property 0x1A 0x00` |
| coolHot | `value[0]` | `property 0x21 0x00` |
| nobodyEnergySaveValue | `value[0]` | `property 0x30 0x00` |
| nobodyEnergySaveInTimeValue | `value[1]` | `property 0x30 0x00` |
| nobodyEnergySaveLowTimeValue | `value[3] * 100 + value[2]` | `property 0x30 0x00` |
| nobodyEnergySavePowerOffValue | `value[4]` | `property 0x30 0x00` |
| nobodyEnergySaveOutTimeValue | `value[5]` | `property 0x30 0x00` |
| windStraightValue | `value[0]` | `property 0x32 0x00` |
| windAvoidValue | `value[0]` | `property 0x33 0x00` |
| filterSecondValue | `value[0]` | `property 0x3D 0x00` |
| filterMinuteValue | `value[1]` | `property 0x3D 0x00` |
| filterHourValue | `value[3] * 100 + value[2]` | `property 0x3D 0x00` |
| filterFullValue | `value[4]` | `property 0x3D 0x00` |
| errorNum | `value[0]` | `property 0x3F 0x00` |
| modeQueryValue | `value[0]` | `property 0x41 0x00` |
| cleanAutoValue | `value[0]` | `property 0x46 0x00` |
| cleanManualValue | `value[1]` | `property 0x46 0x00` |
| highMonitorValue | `value[0]` | `property 0x47 0x00` |
| highMonitorStatusValue | `value[1]` | `property 0x47 0x00` |
| rateSelectValue | `value[0]` | `property 0x48 0x00` |
| energySaveValue | `value[0]` | `property 0x50 0x00` |
| dehumidifyValue | `value[0]` | `property 0x51 0x00` |
| dehumidifyValue | `value[3]` | `property 0x78 0x00` |
| timerDailyValue | `value[0]` | `property 0x52 0x00` |
| comfortAirflowValue | `value[0]` | `property 0x55 0x00` |
| ai_study_control | `value[0]` | `property 0x22 0x00` |
| ai_study_temperature | `value[0]` | `property 0x23 0x00` |
| timer_expired | `value[0]` | `property 0x60 0x00` |
| timer_setting | `value[0]` | `property 0x61 0x00` |
| new_no_wind_sense | `value[0]` | `property 0x70 0x00` |
| wind_radar | `value[0]` | `property 0x71 0x00` |
| wind_radar | `value[13]` | `property 0x78 0x00` |
| area | `value[0]` | `property 0x72 0x00` |
| area | `value[6]` | `property 0x78 0x00` |
| way_out | `value[0]` | `property 0x73 0x00` |
| way_out | `value[12]` | `property 0x78 0x00` |
| quick_mode | `value[0]` | `property 0x74 0x00` |
| quick_mode | `value[14]` | `property 0x78 0x00` |
| change_air | `value[0]` | `property 0x75 0x00` |
| air_clean_switch | `value[0]` | `property 0x76 0x00` |
| air_clean_status | `value[1]` | `property 0x76 0x00` |
| cool_hot_sense | `value[10]` | `property 0x78 0x00` |
| purifier | `value[11]` | `property 0x78 0x00` |
| circle_fan | `value[0]` | `property 0x79 0x00` |
| eco_power_saving | `value[0]` | `property 0x7A 0x00` |
| weak_cool | `value[0]` | `property 0x7B 0x00` |
| high_temperature_wind | `value[0]` | `property 0x7C 0x00` |
| manual_defrost | `value[0]` | `property 0x7D 0x00` |
| ai_eco | `value[0]` | `property 0x89 0x00` |
| swing_louver_remove | `value[0]` | `property 0x8A 0x00` |

### type 0x05 body id 0xB5

| field | bytes / formula | condition |
|---|---|---|
| (number of properties) | `b[1]` |  |
| powerValue | `value[0]` | `property 0x01 0x00` |
| modeValue | `value[0]` | `property 0x02 0x00` |
| temperature | `int(value[0] / 2)` | `property 0x03 0x00` |
| smallTemperature | `frac(value[0] / 2)` | `property 0x03 0x00` |
| errorCode | `value[0]` | `property 0x3F 0x00` |
| highMonitorValue | `value[0]` | `property 0x47 0x00` |
| highMonitorStatusValue | `value[1]` | `property 0x47 0x00` |
| new_no_wind_sense | `value[0]` | `property 0x70 0x00` |
| wind_radar | `value[0]` | `property 0x71 0x00` |
| area | `value[0]` | `property 0x72 0x00` |
| way_out | `value[0]` | `property 0x73 0x00` |
| quick_mode | `value[0]` | `property 0x74 0x00` |
| change_air | `value[0]` | `property 0x75 0x00` |
| air_clean_switch | `value[0]` | `property 0x76 0x00` |
| air_clean_status | `value[1]` | `property 0x76 0x00` |
| circle_fan | `value[0]` | `property 0x79 0x00` |
| eco_power_saving | `value[0]` | `property 0x7A 0x00` |
| weak_cool | `value[0]` | `property 0x7B 0x00` |
| high_temperature_wind | `value[0]` | `property 0x7C 0x00` |
| manual_defrost | `value[0]` | `property 0x7D 0x00` |
| ai_eco | `value[0]` | `property 0x89 0x00` |
| swing_louver_remove | `value[0]` | `property 0x8A 0x00` |

## Value names

- **power**: `0x1`=on, `0x0`=off
- **mode**: `0x1`=auto, `0x2`=cool, `0x3`=dry, `0x4`=heat, `0x5`=fan, `0x6`=smart_dry
- **fanspeed**: `0x0`=auto, `0x50`=high, `0x3c`=mid, `0x14`=low, `0x1`=mute

## Version differences (parsed fields)

| version | added | removed |
|---|---|---|
| 24 | (baseline: 61 fields) | |
| 26 | air_monitor_status, air_monitor_switch, area, change_air, defrost, new_no_wind_sense, quick_mode, radar_area_a_1, radar_area_a_2, radar_area_a_3, radar_area_b_1, radar_area_b_2, radar_area_b_3, radar_area_c_1, radar_area_c_2, radar_area_c_3, radar_status, way_out, wind_radar | - |
| 28 | air_clean_status, air_clean_switch | - |
| 29 | cool_hot_sense, purifier, uvc_set | - |
| 30 | circle_fan, eco_power_saving, real_time_power, total_elec | - |
| 31 | weak_cool | - |
| 32 | high_temperature_wind, manual_defrost, preheat_setting, preheat_working | - |
| 33 | ai_eco, filter_clean, swing_louver_remove | - |

Field positions stay the same across versions; newer versions add fields and values and sometimes widen a bit mask. When in doubt, decode with the newest table.

