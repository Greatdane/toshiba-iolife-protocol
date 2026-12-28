"""Read the status of a Toshiba IoLIFE drum washer-dryer (0xDB) through the IoLIFE cloud relay.

READ-ONLY: this script can only build status queries (message type 0x0003). There is no code
here for any other message type, so it cannot start, stop or change the appliance.

Usage:
    pip install aiohttp pycryptodome
    python3 tools/iolife_status.py               # one reading
    WATCH_MINUTES=60 python3 tools/iolife_status.py   # one reading per minute for an hour

You are asked for your IoLIFE email and password at a prompt, which keeps the password out of
your shell history (IOLIFE_ACCOUNT / IOLIFE_PASSWORD environment variables also work).
IoLIFE allows one session per account: running this logs the phone app out of the same
account. Use a second household account if you can.

Protocol details: docs/cloud-api.md. Field meanings: docs/washer-0xDB.md.
"""

import asyncio
import datetime as dt
import getpass
import hashlib
import json
import os
import sys
from pathlib import Path

import aiohttp
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decode_0xDB import decode, summary  # noqa: E402

HOST = "https://app.iolife.toshiba-lifestyle.com"
# Toshiba IoLIFE app key, as already published in midea-lan/midea-local (midealocal/cloud.py)
# and meitetu/Custom_Iolife_controller.
APP_KEY = "09c4d09f0da1513bb62dc7b6b0af9c11"
APP_ID, APP_SRC, FUN_ID, APP_VERSION = "1203", "203", "0008", "3.4.0"
QUERY = 0x0003


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def md5(s: str) -> str:
    return hashlib.md5(s.encode()).hexdigest()  # noqa: S324 (protocol requirement)


def _cipher(key: str, iv: str | None):
    return AES.new(key.encode(), AES.MODE_CBC, iv.encode()) if iv else AES.new(key.encode(), AES.MODE_ECB)


def aes_dec(hexstr: str, key: str, iv: str | None = None) -> bytes:
    return unpad(_cipher(key, iv).decrypt(bytes.fromhex(hexstr)), 16)


def aes_enc(plain: str, key: str, iv: str | None = None) -> str:
    return _cipher(key, iv).encrypt(pad(plain.encode(), 16)).hex()


def crc16_ccitt(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def query_frame(device_type: int, body: bytes = b"\x00") -> bytes:
    """Build a 55 AA CC 33 status-query frame. Only message type 0x0003 is ever built."""
    n = len(body) + 0x10 + 2
    msg = bytearray(n)
    msg[0:4] = b"\x55\xAA\xCC\x33"
    msg[4:6] = (n - 4).to_bytes(2, "little")
    msg[6], msg[7] = 0x01, device_type
    msg[14:16] = QUERY.to_bytes(2, "little")
    msg[16:16 + len(body)] = body
    msg[n - 2:n] = crc16_ccitt(bytes(msg[: n - 2])).to_bytes(2, "little")
    return bytes(msg)


_counter = iter(range(1, 1 << 30))


def datagram(frame: bytes, appliance_id: str) -> bytes:
    now = dt.datetime.now()
    ts = bytes([(now.microsecond // 1000) & 0xFF, now.second, now.minute, now.hour % 12,
                now.day, now.month - 1, now.year % 100, now.year // 100])
    length = len(frame) + 56
    pkt = bytearray(b"\x5A\x5A\x01\x00") + length.to_bytes(2, "little") + (32).to_bytes(2, "little")
    pkt += next(_counter).to_bytes(4, "little") + ts
    pkt += int(appliance_id).to_bytes(8, "little")[:6] + bytes(14) + frame + bytes(16)
    return bytes(pkt)


def to_csv(b: bytes) -> str:
    return ",".join(str(x - 256 if x > 127 else x) for x in b)


def from_csv(s: str) -> bytes:
    return bytes((int(p) + 256) % 256 for p in s.split(",") if p.strip())


class IoLifeClient:
    def __init__(self, http: aiohttp.ClientSession) -> None:
        self.http = http
        self.session_id: str | None = None
        self.key: str | None = None
        self.iv: str | None = None

    def base(self) -> dict:
        p = {"format": "2", "stamp": dt.datetime.now().strftime("%Y%m%d%H%M%S"),
             "language": "ja_JP", "appId": APP_ID, "src": APP_SRC}
        if self.session_id:
            p["sessionId"] = self.session_id
        return p

    async def post(self, endpoint: str, params: dict) -> dict:
        path = f"/v1/{endpoint}"
        query = "&".join(f"{k}={v}" for k, v in sorted((k, str(v)) for k, v in params.items()))
        data = {**params, "sign": sha256(path + query + APP_KEY)}
        async with self.http.post(HOST + path, data=data, timeout=aiohttp.ClientTimeout(total=30)) as r:
            text = await r.text()
        try:
            data = json.loads(text)
        except ValueError:
            data = None
        if not isinstance(data, dict):
            return {"errorCode": "non-json", "msg": text.strip()[:200]}
        return data

    async def login(self, email: str, password: str) -> None:
        d = await self.post("user/login/id/get", self.base() | {"clientType": "1", "loginAccount": email})
        login_id = (d.get("result") or {}).get("loginId")
        if not login_id:
            raise RuntimeError(f"login id failed: {d.get('errorCode')} {d.get('msg')}")
        d = await self.post("user/login", self.base() | {
            "clientType": "1", "loginAccount": email,
            "password": sha256(login_id + sha256(password) + APP_KEY),
            "iampwd": sha256(login_id + md5(md5(password)) + APP_KEY),
            "pushType": "4", "pushToken": "false",
        })
        res = d.get("result") or {}
        if not res.get("accessToken"):
            raise RuntimeError(f"login failed: {d.get('errorCode')} {d.get('msg')}")
        app_crypto = md5(APP_KEY)[:16]
        self.session_id = res["sessionId"]
        self.key = aes_dec(res["accessToken"], app_crypto).decode()
        self.iv = aes_dec(res["randomData"], app_crypto).decode() if res.get("randomData") else None

    async def appliances(self) -> list[dict]:
        d = await self.post("appliance/user/home/page/list/info",
                            self.base() | {"appVersion": APP_VERSION, "clientType": "1"})
        return d.get("result") or []

    async def status_body(self, appliance_id: str, device_type: int = 0xDB) -> tuple[bytes | None, dict]:
        """Send one status query. Returns (body, raw response); body is None if there was no reply."""
        order = aes_enc(to_csv(datagram(query_frame(device_type), appliance_id)), self.key, self.iv)
        d = await self.post("appliance/transparent/send",
                            self.base() | {"applianceId": appliance_id, "funId": FUN_ID, "order": order})
        reply = (d.get("result") or {}).get("reply") if isinstance(d.get("result"), dict) else None
        if not reply:
            return None, d
        raw = from_csv(aes_dec(reply, self.key, self.iv).decode())
        frame_len = int.from_bytes(raw[4:6], "little") - 56
        if frame_len <= 18:
            return None, {"errorCode": "short-reply", "msg": raw.hex()}
        frame = raw[40:40 + frame_len]
        return frame[16:-2], d


async def main() -> None:
    email = os.environ.get("IOLIFE_ACCOUNT") or input("IoLIFE email: ").strip()
    password = os.environ.get("IOLIFE_PASSWORD") or getpass.getpass("IoLIFE password (hidden): ")
    minutes = int(os.environ.get("WATCH_MINUTES", "0"))
    async with aiohttp.ClientSession() as http:
        c = IoLifeClient(http)
        await c.login(email, password)
        washers = [a for a in await c.appliances() if a.get("type") == "0xDB"]
        if not washers:
            print("No 0xDB washer on this account.")
            return
        w = washers[0]
        wid = str(w["id"])
        print(f"{w.get('modelName')} (pluginType {w.get('pluginType')}, online={w.get('onlineStatus')})")
        end = dt.datetime.now() + dt.timedelta(minutes=minutes)
        while True:
            now = f"{dt.datetime.now():%H:%M:%S}"
            try:
                body, d = await c.status_body(wid)
                state = decode(body) if body is not None else None
            except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
                body, d, state = None, {"errorCode": type(err).__name__, "msg": str(err)}, None
            if body is None or state is None:
                if str(d.get("errorCode")) == "1307":
                    print(f"{now}  off (appliance offline)")
                else:
                    print(f"{now}  no reply: {d.get('errorCode')} {d.get('msg')}")
            else:
                print(f"{now}  {summary(state)}")
                print(f"          body {body.hex()}")
            if dt.datetime.now() >= end:
                break
            await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
