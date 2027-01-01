# Toshiba IoLIFE appliance protocol notes

Community notes on reading **Toshiba Lifestyle IoLIFE** appliances (Japan): washers, air
conditioners, fridges, ovens and rice cookers. The goal is to let Home Assistant and other
tools read them.

Unofficial; not affiliated with Toshiba Lifestyle or Midea. All names and trademarks belong to
their owners. This repository contains no Toshiba code and no app files. The specs are my own
description of the data format, worked out by analysing the decoders inside the IoLIFE app
([how the specs were made](docs/how-the-specs-were-made.md)).

## Background

IoLIFE appliances are built on Midea's appliance platform. Each appliance talks to its Wi-Fi
module in small binary messages ("UART frames"). The IoLIFE cloud can pass these frames to the
appliance and return its reply; this is the cloud **relay**.

Home Assistant's built-in Midea / Toshiba Lifestyle integration (midea-local) talks to
appliances on the local network instead. For that it needs a token and key from the cloud
endpoint `/v1/iot/secure/getToken`. On the Toshiba IoLIFE cloud this endpoint returns error
9999 (`内部処理でエラーが発生しました`), and the setup stops with *"Could not get a valid token
and key from the cloud"*. This was seen on a TW-127XP4L, and a TW-127XP2R owner reported the same
failure; see [midea-local#1145](https://github.com/midea-lan/midea-local/issues/1145).

What does work is the path the IoLIFE app itself uses: the relay. These notes describe the
relay and the byte layout of each appliance type.

## What has been tested

**I have tested only one appliance, a TW-127XP4L(W) drum washer-dryer, because it is the only
one I have.** On it, status reads work over the cloud relay, and every washer state from before
start to finished (washing, rinsing, spinning, drying, soft keep) was decoded and matched what
the app showed.

**A second model, the TW-127XP2R(W), was confirmed by another owner** (thanks,
[@DibbleJP](https://github.com/DibbleJP)): same layout, including the paused and tub clean
states. See [data/](data/README.md).

| type | appliance | state |
|---|---|---|
| 0xDB | Drum washer-dryer | tested on two models: TW-127XP4L(W) and TW-127XP2R(W) (status reads only) |
| 0xAC | Air conditioner | base status layout matches the hardware-tested work in [meitetu/Custom_Iolife_controller](https://github.com/meitetu/Custom_Iolife_controller); not tested by me |
| 0xBF, 0xCA, 0xDA, 0xEA, 0x51 | oven, fridge, top-load washer, rice cooker, sensor | from the app's decoder tables only; **untested** |

Only **status queries** have been sent. The specs also list control messages as the app
defines them, but none were tried, and sending them is at your own risk.

If you own one of these appliances and can confirm or correct a field, please use the
[share appliance data](https://github.com/Greatdane/toshiba-iolife-protocol/issues/new?template=appliance-data.yml)
form, or open a pull request.

## Contents

| | |
|---|---|
| [docs/cloud-api.md](docs/cloud-api.md) | Login, request signing, the relay, frame format, error codes |
| [docs/washer-0xDB.md](docs/washer-0xDB.md) | Drum washer-dryer status: field guide and a real cycle |
| [docs/how-the-specs-were-made.md](docs/how-the-specs-were-made.md) | Where the field maps come from, and their limits |
| [specs/](specs/README.md) | Field maps for every IoLIFE device type in the app |
| [data/](data/README.md) | Real status replies: a whole wash cycle and two drying runs from a TW-127XP4L, three cycles from a TW-127XP2R |
| [tools/](#tools) | My scripts: a read-only status client, a decoder and the spec generator |

## Tools

All Python 3, written for this project.

- `tools/iolife_status.py`: reads a drum washer's status through the cloud relay, once or every
  minute (`WATCH_MINUTES=60`). It can only build status queries, so it cannot control the
  appliance. Needs `pip install aiohttp pycryptodome`. It asks for your IoLIFE email and
  password at a prompt, which keeps the password out of your shell history. **IoLIFE allows one
  session per account**, so running it logs the phone app out; use a second household account
  if you can.
- `tools/decode_0xDB.py`: decodes a washer status body. Run it with no arguments to decode the
  sample cycle in `data/`.
- `tools/gen_specs.py`: regenerates `specs/` from decoder files you have extracted yourself
  (see [how the specs were made](docs/how-the-specs-were-made.md)).

Using the IoLIFE cloud from your own scripts is unofficial and may be against the IoLIFE terms
of use. Use it at your own risk, and poll gently: once a minute worked fine.

## Share your data

I only have one appliance, so data from other owners is the best way to make these specs (and
the Home Assistant integration) complete. If you have any IoLIFE appliance, please share some
status readings with the
[share appliance data](https://github.com/Greatdane/toshiba-iolife-protocol/issues/new?template=appliance-data.yml)
issue form, ideally a whole cycle together with what the app showed. The Home Assistant
integration records them for you in `config/toshiba_iolife_capture.csv`. Shared data is added to
[data/](data/README.md) with credit.

## Related work

- [midea-lan/midea-local](https://github.com/midea-lan/midea-local): the Midea/Toshiba LAN library used by Home Assistant
- [meitetu/Custom_Iolife_controller](https://github.com/meitetu/Custom_Iolife_controller): IoLIFE cloud API notes and an AC integration
- [monyuonyu/home-appliance-notes](https://github.com/monyuonyu/home-appliance-notes): IoLIFE notes
- [ngoc-minh-do/toshiba-iolife](https://github.com/ngoc-minh-do/toshiba-iolife): IoLIFE AC work

## License

- Documentation, specs and data: [CC BY 4.0](LICENSE).
- Code in `tools/`: [MIT](tools/LICENSE).
