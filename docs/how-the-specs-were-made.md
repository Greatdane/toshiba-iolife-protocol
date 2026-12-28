# How the specs were made

The IoLIFE app's screens do not decode appliance data themselves. For each appliance type the
app has a decoder that turns the raw body bytes into named properties, and named properties back
into bytes. These decoders ship inside the IoLIFE Android app's assets, obfuscated with the same
scheme midea-local already handles for Midea appliance decoder files. The Midea-style cloud
endpoints that serve such files for other Midea apps are not available on the IoLIFE cloud.

We analysed the decoders in our own copy of the app, for interoperability: so the appliances can
be read by other software. The tables in [specs/](../specs/README.md) are our description of the
data format: byte positions, bit masks, formulas in a neutral notation, and value names.
`tools/gen_specs.py` produces them from the decoder files. No decoder code is included in this
repository, and we don't distribute the decoders or tools to unpack them.

If you have your own copy of the app, you can inspect it in the same way. Please keep the app
files to yourself, since they are Toshiba's code, and contribute corrections as changes to the
tables. Reverse engineering may be restricted by the app's terms of use; check your local law.

## Versions

Each appliance type has several decoder versions (listed at the top of each spec). Byte
positions stay the same across versions. Newer versions add fields and values, and sometimes
widen a bit mask. For 0xDB, for example:

- byte 17 `defaultDry` grows from mask 0x01 to 0x03 in v29;
- byte 28 `appCourseNumber` grows from 0x07 to 0x0F in v29;
- byte 15 bit 0x10 changes from "1000 rpm spin" to "low noise" in v27.

The appliance list reports a `pluginType` such as `0xDB24`. It is not clear that the number
selects the decoder version. The tested 0xDB24 washer sent values that are only named in newer
versions (byte 22 = 0x50, byte 17 = 0x42). So decode with the newest table.

## Limits

- The tables are extracted automatically. Fields that depend on a condition show it in the
  "condition" column. Check a field against a real appliance before relying on it.
- The decoders describe what the app can send and understand, not what every model supports.
