# Toshiba IoLIFE appliance field maps

Unofficial; not affiliated with Toshiba Lifestyle or Midea.

One page per appliance type. The tables are my own description of the data format, derived by analysing the decoders that ship with the IoLIFE Android app (see [how the specs were made](../docs/how-the-specs-were-made.md)). No Toshiba code is included.

**I have tested only one appliance, a TW-127XP4L drum washer-dryer, because it is the only one I have** (see [the washer guide](../docs/washer-0xDB.md)); another owner confirmed the same layout on a TW-127XP2R. The AC base layout also matches another project's hardware-tested table. Everything else is untested; corrections from owners are welcome.

| type | appliance | app decoder versions | fields (latest) | status | spec |
|---|---|---|---|---|---|
| 0x51 | Type 0x51 (battery sensor with camera trigger; exact product unknown) | 4 | 15 | untested | [51.md](51.md) |
| 0xAC | Air conditioner | 24, 26, 28, 29, 30, 31, 32, 33 | 97 | partly cross-checked | [AC.md](AC.md) |
| 0xBF | Microwave / steam oven range | 2, 3, 4, 5, 6, 7, 8, 9 | 59 | untested | [BF.md](BF.md) |
| 0xCA | Refrigerator | 21, 22, 24, 25, 27, 28, 29, 30, 31 | 116 | untested | [CA.md](CA.md) |
| 0xDA | Top-load washer (washer-dryer) | 1, 2, 3, 4 | 148 | untested | [DA.md](DA.md) |
| 0xDB | Front-load (drum) washer-dryer | 24, 25, 26, 27, 29, 30, 33, 34 | 147 | tested (two models) | [DB.md](DB.md) |
| 0xEA | Rice cooker | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 28 | untested | [EA.md](EA.md) |
