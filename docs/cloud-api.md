# IoLIFE cloud API (as used for status reads)

Tested December 2026 against `https://app.iolife.toshiba-lifestyle.com` with an IoLIFE (Japan)
account. Builds on [meitetu's API spec](https://github.com/meitetu/Custom_Iolife_controller).
Unofficial: using the cloud from your own scripts may be against the IoLIFE terms of use.

Responses are JSON. Success is `errorCode` `"0"`, with the data under `result`.

## Requests

- `POST https://app.iolife.toshiba-lifestyle.com/v1/<endpoint>`, form-encoded.
- Common parameters: `format=2`, `stamp=<YYYYMMDDhhmmss>`, `language=ja_JP`, `appId=1203`,
  `src=203`, plus `sessionId` after login.
- `sign = sha256(path + query + APP_KEY)`, where `path` is `/v1/<endpoint>`, `query` is all
  parameters sorted by name and joined as `k=v&k=v`, and `APP_KEY` is the Toshiba app key
  already published in midea-local (`midealocal/cloud.py`, the Toshiba cloud entry) and in
  meitetu's spec.

## Login

1. `user/login/id/get` with `clientType=1`, `loginAccount=<email>` → `result.loginId`.
2. `user/login` with:
   - `clientType=1`, `loginAccount=<email>`, `pushType=4`, `pushToken=false`
   - `password = sha256(loginId + sha256(password) + APP_KEY)`
   - `iampwd = sha256(loginId + md5(md5(password)) + APP_KEY)`

   → `result.sessionId`, `result.accessToken` and sometimes `result.randomData` (both hex strings).
3. **Data key** = AES-128-ECB-decrypt(`accessToken`, key = `md5(APP_KEY)[:16]` as ASCII).
   If `randomData` is present, decrypt it the same way; it is the IV and relay payloads use
   CBC. Otherwise relay payloads use ECB. The tested account had no `randomData`.
   The decrypted data key (and IV) are 16-character ASCII strings, used as-is as the AES key.
   All AES in this API uses PKCS#7 padding.

**One session per account.** Logging in from a script logs the phone app out (and the other
way round). Use a second household account for automation: invite it to the appliance in the
app.

## Appliance list

`appliance/user/home/page/list/info` (`appVersion=3.4.0`, `clientType=1`) lists appliances with
`id`, `type` (for example `0xDB`), `modelNumber`, `pluginType` (for example `0xDB24`) and
`onlineStatus` (`0` = powered off or offline).

## Relay: `appliance/transparent/send`

Parameters: `applianceId=<id>`, `funId=0008`, `order=<encrypted datagram>`.

`order` = AES(data key) of the datagram written as **comma-separated signed decimal bytes**
(`-128..127`, e.g. `90,90,1,0,...`), encrypted and sent as a hex string. The reply's `result.reply` is decoded the
same way in reverse.

### Datagram (`5A 5A`), little-endian

| offset | size | value |
|---|---|---|
| 0 | 2 | `5A 5A` |
| 2 | 2 | `01 00` |
| 4 | 2 | total length (= frame length + 56) |
| 6 | 2 | `20 00` |
| 8 | 4 | message counter |
| 12 | 8 | time: milliseconds (low byte), s, min, hour % 12, day, month − 1, year % 100, year / 100 |
| 20 | 6 | appliance id, low 6 bytes |
| 26 | 14 | zero |
| 40 | n | UART frame (below) |
| 40+n | 16 | zero |

In the reply the UART frame starts at offset 40, with length = total length − 56.

### UART frame (`55 AA CC 33`)

| offset | size | value |
|---|---|---|
| 0 | 4 | `55 AA CC 33` |
| 4 | 2 | frame length − 4 (LE) |
| 6 | 1 | `01` |
| 7 | 1 | device type (`0xDB`, `0xAC`, …) |
| 8 | 6 | zero |
| 14 | 2 | message type (LE): `0x0003` query, `0x0002` control; query replies come back as `0x8003` (control replies are expected as `0x8002`, not observed) |
| 16 | n | body |
| 16+n | 2 | CRC-16/CCITT (poly 0x1021, init 0) over all previous bytes, LE |

Example: the drum washer status query (body `00`) is
`55aacc330f0001db000000000000030000e687`.

The air conditioner uses a different query body; see [specs/AC.md](../specs/AC.md).

## Error codes seen

| code / reply | meaning |
|---|---|
| 1307 `The appliance is offline` | appliance is off (washers power off by themselves after a cycle) |
| `The upstream server is timing out` (plain text, not JSON) | relay timeout; retry |
| 1002 `Invalid param empty: order` | missing or empty `order` |
| 3001 `Request url not found` | unknown endpoint |
| 9999 on `iot/secure/getToken` | the reason the LAN integration cannot be set up |
| 3191 | not observed; the app's messages describe it as another user operating the appliance (他のユーザが操作中です) |

A polling interval of about 60 seconds worked without problems.

## Not available

- No LAN token/key (`/v1/iot/secure/getToken` returns 9999; `/v2` returns 3001).
- No cloud download of the appliance decoder files (the Midea-style Lua endpoints return 3001,
  and `appliance/protocol/lua/get` returns 3002 for every request form tried). The decoders
  ship inside the app instead; see [how-the-specs-were-made.md](how-the-specs-were-made.md).
