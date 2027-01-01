"""Generate per-device-type field maps from the IoLIFE app's appliance decoders.

Usage: python3 tools/gen_specs.py <folder with T_0008_*.lua decoder files> [output folder]

Input : T_0008_<TYPE>_<VER>.lua decoders from your own copy of the IoLIFE app (keep them private;
        `lua/` and `*.lua` are git-ignored). Default input folder: lua/
Output: <TYPE>.md + README.md: tables of byte positions, masks and value names in a neutral
        notation. No decoder code is copied. Default output folder: specs/

Extraction is heuristic: assignments that read the message bytes inside the byte-parsing
functions, grouped by the message type and body id they are under; value names from the
"<field> == <n> -> <name>" branches. Review the output before publishing.
"""

import re
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "lua"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "specs"

TYPE_NAMES = {
    "AC": "Air conditioner",
    "BF": "Microwave / steam oven range",
    "CA": "Refrigerator",
    "DA": "Top-load washer (washer-dryer)",
    "DB": "Front-load (drum) washer-dryer",
    "EA": "Rice cooker",
    "51": "Type 0x51 (battery sensor with camera trigger; exact product unknown)",
}
TESTED = {
    "DB": ("**Tested on two models: my TW-127XP4L(W) (pluginType 0xDB24) and an owner's "
           "TW-127XP2R(W), December 2026.** Status reads work over the cloud relay, and the fields that "
           "changed during real wash, drying and tub clean cycles (state b[19] including paused and tub "
           "clean, stages b[18], mode, course, remaining time, finish time, clock, the recalculating "
           "flag, door open) matched the app and the machine. All other fields and values "
           "are from the decoder tables and unconfirmed. Guide with the observed cycle: "
           "[docs/washer-0xDB.md](../docs/washer-0xDB.md)."),
    "AC": ("The base status layout (body id `0xC0`) matches the table that "
           "[meitetu/Custom_Iolife_controller](https://github.com/meitetu/Custom_Iolife_controller) "
           "tested on a RAS-G221E8P: power b[1] bit 0, mode b[2] high nibble, fan b[3], target b[4]/2, "
           "humidity b[10], swing b[11], indoor b[13], outdoor b[14], eco/purifier b[16]. I have not "
           "tested an AC myself."),
}
NOTES = {
    "DB": ("- The app derives the displayed state from `processDetail` (b[19]); see the guide for the labels. "
           "`machineStatus` (b[22]) read 0x50 throughout on the tested washer.\n"
           "- Washer off: no reply; the cloud returns errorCode 1307.\n"
           "- Body id `0xFE` (information frame) also carries, not expanded below: firmware version "
           "b[9..15], machine name b[16..33] and a 1025-byte EEPROM dump b[34..1058]; the listed fields "
           "continue from b[1060].\n"
           "- `inventoryUsageType`: 0x2 = softener, any other value = detergent."),
    "DA": ("- Same layout family as 0xDB; the 0xDB state labels likely apply but are unconfirmed for "
           "top-load models.\n"
           "- Body id `0xFE` (information frame) carries firmware, machine name and an EEPROM dump in "
           "the gap before the listed high offsets, as for 0xDB."),
    "AC": ("- The full-state reply is body id `0xC0` (`0xD0` in notifications). Body ids `0xB0`/`0xB1` "
           "carry a list of properties: b[1] = number of properties, then entries of "
           "`id (2 bytes) | result (1) | length (1) | value...`. In those tables `value[n]` is the n-th "
           "value byte of the entry with the given property id (id written low byte first). Body id `0xB5` "
           "entries have no result byte: `id (2) | length (1) | value...`.\n"
           "- Status query used by meitetu: body `41 81 00 FF`, 16 × `00`, a random byte, then CRC-8/854; "
           "message type 0x0003.\n"
           "- `int(x)` / `frac(x)`: integer and fractional part (the target temperature is sent in "
           "half degrees)."),
    "CA": ("- midea-local already supports Toshiba 0xCA fridges over the local network; this table may "
           "list more fields."),
    "EA": ("- In the rice-cooker decoder the message type is written as two bytes (frame byte 14 << 8 | "
           "byte 15): `0x0280` = reply 0x8002, `0x0380` = reply 0x8003, `0x0400` = type 0x0004, "
           "`0x0A00` = type 0x000A.\n"
           "- Boolean-style tables list only the 0 value; any other value is the opposite."),
    "51": ("- Status query: body `00`, message type 0x0003. The reply carries temperature, light and "
           "battery; their scale is not defined in the app's decoder."),
}
PARSE_FN = re.compile(r"ByByte|binToModel|messageByteToProperty", re.I)
HELPER_FN = re.compile(r"messageByteToProperty\w*", re.I)
QUERY_FN = re.compile(r"jsonToData|getTotalMsg|jsonToModel", re.I)
KW = re.compile(r"\b(function|if|then|elseif|else|end|for|while|do|repeat|until)\b")
MB = r"(?:the)?[mM]essageBytes"
INTERMEDIATE = ("temp", "tmp", "value", "v", "data")


def functions(src: str) -> list[tuple[str, str]]:
    """Split source into (name, body) using a keyword block scanner."""
    out = []
    for m in re.finditer(r"\bfunction\s+([A-Za-z_][\w.]*)\s*\(", src):
        depth = 0
        for k in KW.finditer(src, m.start()):
            w = k.group(1)
            if w in ("function", "if", "for", "while", "repeat"):
                depth += 1
            elif w in ("end", "until"):
                depth -= 1
                if depth == 0:
                    out.append((m.group(1), src[m.start():k.end()]))
                    break
    return out


def prepare(body: str) -> str:
    """Rewrite multi-value and loop-copy constructs into simple assignments the parser understands."""
    # a, b = math.modf(E)  ->  a = int(E)  b = frac(E)
    body = re.sub(r'keyP\["(\w+)"\]\s*,\s*keyP\["(\w+)"\]\s*=\s*math\.modf\(((?:[^()]|\([^()]*\))*)\)',
                  r'keyP["\1"] = INTPART(\3) keyP["\2"] = FRACPART(\3)', body)

    # for i = 1, N do t[i] = messageBytes[K + i] end ... proTable.F = string2hexstring(...)
    def loop(m: re.Match) -> str:
        n, k = int(m.group(1)), int(m.group(3))
        f = re.search(r"proTable\.(\w+)\s*=\s*string2hexstring", body[m.end():m.end() + 200])
        name = f.group(1) if f else "(bytes)"
        return f" proTable.{name} = HEXRANGE(messageBytes[{k + 1}], messageBytes[{k + n}]) "
    body = re.sub(rf"for\s+i\s*=\s*1\s*,\s*(\d+)\s+do\s+(\w+)\[i\]\s*=\s*{MB}\[(\d+)\s*\+\s*i\]\s+end", loop, body)
    body = re.sub(r"proTable\.\w+\s*=\s*string2hexstring\(\w+\)", " ", body)
    return body


def readable(expr: str) -> str:
    """Render a Lua expression in neutral C-like notation."""
    e = re.sub(r"\s+", " ", expr.strip().rstrip(";"))
    e = re.sub(rf"{MB}\s*\[\s*cursor\s*\+\s*(\d+)\s*\]", lambda m: f"value[{int(m.group(1)) - 4}]", e)
    e = re.sub(rf"{MB}\s*\[\s*([^\]]+?)\s*\]", r"b[\1]", e)
    e = re.sub(r'keyB\["(\w+)"\]', r"\1", e)
    e = re.sub(r'(?:the)?[pP]ropertyTable\["(\w+)"\]|proTable\.(\w+)|keyP\["(\w+)"\]|keyP\.(\w+)',
               lambda m: next(g for g in m.groups() if g), e)
    ops = {"band": "&", "bor": "|", "rshift": ">>", "lshift": "<<", "bxor": "^"}
    prev = None
    while prev != e:
        prev = e
        e = re.sub(r"bit\.(band|bor|rshift|lshift|bxor)\(\s*((?:[^(),]|\([^()]*\))+?)\s*,\s*((?:[^(),]|\([^()]*\))+?)\s*\)",
                   lambda m: f"({m.group(2)} {ops[m.group(1)]} {m.group(3)})", e)
    e = re.sub(r"HEXRANGE\(b\[(\d+)\], b\[(\d+)\]\)", r"b[\1..\2] (raw bytes)", e)
    e = e.replace("INTPART(", "int(").replace("FRACPART(", "frac(").replace("math.floor(", "floor(")
    e = re.sub(r"hexToSignedInt\(([^,()]+),([^()]+)\)", r"signed16(\1 << 8 | \2)", e)
    e = re.sub(r"getMenuCodeType\((\w+)\)\s*==\s*(\d+)", r"menu type of \1 is \2", e)
    e = re.sub(r"b\[(\d+)\]\s*~=\s*nil", lambda m: f"body longer than {m.group(1)} bytes", e)
    e = e.replace("~=", "!=").replace(" and ", " && ").replace(" or ", " || ").replace(")or ", ") || ")
    e = re.sub(r"\bnot\b ", "!", e)
    e = re.sub(r"\(\s*(\w+(?:\[[^\]]+\])?)\s*\)", r"\1", e)
    prev = None
    while prev != e:
        prev = e
        e = re.sub(r"\(\(([^()]*)\)\)", r"(\1)", e)
    return e


def prop_id(cond: str) -> str:
    m = re.search(r"value\[-4\] == (0x[0-9A-Fa-f]+) && value\[-3\] == (0x[0-9A-Fa-f]+)", cond)
    return f"property {m.group(1)} {m.group(2)}" if m else cond


TARGET = (r'(?:(?:the)?[pP]ropertyTable\["(\w+)"\]|proTable\.(\w+)|keyP\["(\w+)"\]|keyP\.(\w+)'
          r'|(?<![\w.\]"])([a-zA-Z_]\w*))')
STMT_END = (r'(?=\s+(?:proTable\.|(?:the)?[pP]ropertyTable\[|keyP\[|keyP\.|local\b|if\b|elseif\b|else\b|end\b|for\b|'
            r'return\b|streams\[|cursor\b|[a-zA-Z_]\w*(?:\[[^\]]*\])?\s*=[^=])|\s*$)')
CALL_RE = re.compile(rf"\b({HELPER_FN.pattern})\s*\(")


def parse_assignments(body: str):
    """Return ([(field, expr, conditions)], [(helper name, conditions)])."""
    res, calls, stack, temps = [], [], [], {}
    events = [(m.start(), m.group(1), re.sub(r"\s+", " ", m.group(2)).strip(), m.end())
              for m in re.finditer(r"\b(if|elseif)\b(.*?)\bthen\b", body, re.S)]
    events += [(t.start(), t.group(1), "", t.end()) for t in KW.finditer(body)
               if t.group(1) in ("else", "end", "for", "while", "function")]
    events.sort()
    assign_re = re.compile(TARGET + r"\s*=\s*(?!=)(.+?)" + STMT_END, re.S)
    cursor = 0
    for start, kind, cond, end in events + [(len(body), "eof", "", len(body))]:
        chunk = body[cursor:start]
        for c in CALL_RE.finditer(chunk):
            calls.append((c.group(1), tuple(stack)))
        for a in assign_re.finditer(chunk):
            name = next(g for g in a.groups()[:5] if g)
            expr = a.group(6)
            if name in ("local", "messageBytes", "theMessageBytes", "cursor", "propertyNumber", "i"):
                if name == "propertyNumber":
                    res.append(("(number of properties)", readable(expr), tuple(stack)))
                continue
            if name in INTERMEDIATE:
                if re.search(MB, expr):
                    temps[name] = readable(expr)
                continue
            uses = [t for t in temps if re.search(rf"\b{t}\b", expr)]
            if uses or re.search(MB, expr):
                r = readable(expr)
                for t in uses:
                    r = re.sub(rf"\b{t}\b", temps[t], r)
                res.append((name, r, tuple(stack)))
        if kind in ("if", "for", "while", "function"):
            stack.append(cond if kind == "if" else kind)
        elif kind == "elseif" and stack:
            stack[-1] = cond
        elif kind == "else" and stack:
            stack[-1] = "otherwise"
        elif kind == "end" and stack:
            stack.pop()
        cursor = end
    return res, calls


IS_MSG = re.compile(rf"dataType|{MB}\s*\[\s*0\s*\]|functionType|bodyType")


HEX = r"(0x[0-9A-Fa-f]+)"


def _describe(cond: str) -> tuple[list[str], list[str], str | None]:
    """Return (types, body ids, paired text) for one condition."""
    alts = [a for a in re.split(r"\|\|", cond) if a.strip()]
    pairs = [(re.findall(rf"dataType\s*==\s*{HEX}", a), re.findall(rf"b\[0\]\s*==\s*{HEX}", a)) for a in alts]
    if all(t and i for t, i in pairs):
        return [], [], " or ".join(f"type {t[0]} body id {i[0]}" for t, i in pairs)
    return [t for ts, _ in pairs for t in ts], [i for _, ids in pairs for i in ids], None


def message_key(conds: tuple[str, ...]) -> str:
    types, ids, texts = [], [], []
    for c in conds:
        if not IS_MSG.search(c):
            continue
        t, i, paired = _describe(readable(c))
        types += t
        ids += i
        if paired:
            texts.append(paired)
    if types and not texts:  # a paired condition already says which types apply
        texts.append("type " + " / ".join(dict.fromkeys(types)))
    if ids:
        texts.append("body id " + " / ".join(dict.fromkeys(ids)))
    return ", ".join(texts) or "(any)"


def extra_conds(conds: tuple[str, ...]) -> str:
    rest = [prop_id(readable(c)) for c in conds if c not in ("for", "function", "while")
            and not IS_MSG.search(c) and not re.search(r"#binData|#messageBytes|#theMessageBytes", c)]
    return "; ".join(rest)


VALUE_RE = re.compile(
    r"(?:proTable\.|(?:the)?[pP]ropertyTable\[\"|keyP\[\"|\b)([A-Za-z_]\w*)\"?\]?\s*\)?\s*==\s*(0x[0-9A-Fa-f]+|\d+)\s*\)?\s*then\s+"
    r"streams\[(?:keyTable\.)?\"?(\w+)\"?\]\s*=\s*\"([^\"]*)\"")
BITVAL_RE = re.compile(
    r"bit\.band\((?:proTable\.|propertyTable\[\")(\w+)\"?\]?\s*,\s*(0x[0-9A-Fa-f]+)\)\s*==\s*0x[0-9A-Fa-f]+\s*\)?\s*then\s+"
    r"streams\[(?:keyTable\.)?(\w+)\]\s*=\s*\"([^\"]*)\"")


def value_tables(src: str, keymap: dict) -> "OrderedDict[str, list]":
    vals: "OrderedDict[str, list]" = OrderedDict()
    for prop, num, key, name in VALUE_RE.findall(src):
        if prop in ("value", "functionType") and key in ("key",):
            continue
        label = keymap.get(key, key)
        lst = vals.setdefault(f"{prop} → {label}", [])
        if (int(num, 0), name) not in lst:
            lst.append((int(num, 0), name))
    for prop, mask, key, name in BITVAL_RE.findall(src):
        lst = vals.setdefault(f"{prop} & {mask} → {keymap.get(key, key)}", [])
        if (mask, name) not in lst:
            lst.append((mask, name))
    return vals


def constant_groups(src: str) -> "OrderedDict[str, list]":
    """Group BYTE_<GROUP>_<NAME> = n constants into value tables (used by the AC decoder)."""
    groups: "OrderedDict[str, list]" = OrderedDict()
    seen = set()
    for k, v in re.findall(r'keyB\["BYTE_(\w+)"\]\s*=\s*(0x[0-9A-Fa-f]+|\d+)', src):
        if k in seen:
            continue
        seen.add(k)
        parts = k.split("_")
        if len(parts) < 2 or parts[0] not in ("POWER", "MODE", "FANSPEED"):
            continue
        groups.setdefault(parts[0].lower(), []).append((int(v, 0), "_".join(parts[1:]).lower()))
    return OrderedDict((g, v) for g, v in groups.items() if len(v) >= 2)


def query_bodies(fns: list[tuple[str, str]]) -> list[str]:
    firsts, rest = [], []
    for name, body in fns:
        if not QUERY_FN.search(name):
            continue
        for m in re.finditer(r"assembleUart\(\s*(\w+)\s*,\s*(0x0*3)\s*\)", body):
            seg = body[max(0, m.start() - 700):m.start()]
            q = seg.rfind("if (query)")
            seg = seg[q:] if q >= 0 else (seg[seg.rfind("query"):] if "query" in seg else seg)
            for i, v in re.findall(rf"{m.group(1)}\[(\d+)\]\s*=\s*(0x[0-9A-Fa-f]+|\d+)", seg):
                (firsts if i == "0" else rest).append((int(i), int(v, 0)))
    if not firsts:
        return []
    ids = sorted({v for _, v in firsts})
    out = [f"body `{ids[0]:02x}`" + (f" (other query body ids in the decoder: {', '.join(f'`{x:02x}`' for x in ids[1:])})" if len(ids) > 1 else "")]
    if rest:
        out.append("further bytes set in some queries: " + ", ".join(f"b[{i}]=0x{v:02x}" for i, v in sorted(set(rest))))
    return out


def analyse(path: Path) -> dict:
    src = path.read_text(encoding="utf-8", errors="replace")
    keymap = dict(re.findall(r'(KEY_\w+)\s*=\s*"([^"]+)"', src))
    fns = [(n, prepare(b)) for n, b in functions(src)]
    msgs: "OrderedDict[str, OrderedDict]" = OrderedDict()
    helper_keys: dict[str, list[str]] = defaultdict(list)
    parsed = {}
    for name, body in fns:
        if PARSE_FN.search(name):
            parsed[name] = parse_assignments(body)
            for helper, conds in parsed[name][1]:
                k = message_key(conds)
                if k not in helper_keys[helper]:
                    helper_keys[helper].append(k)
    for name, (assigns, _) in parsed.items():
        for field, expr, conds in assigns:
            if HELPER_FN.fullmatch(name):
                label = re.sub(r"messageByteToPropertyTableForFunctionType", "", name)
                keys = [k for k in helper_keys.get(name, []) if k != "(any)"] or ["(any)"]
                mk = f"{label}: {'; '.join(keys)}"
            else:
                mk = message_key(conds)
            msgs.setdefault(mk, OrderedDict()).setdefault(field, []).append((expr, extra_conds(conds)))
    ver = re.search(r"local\s+version\s*=\s*(\d+)", src)
    return {
        "version": int(ver.group(1)) if ver else int(path.stem.rsplit("_", 1)[1]),
        "messages": msgs,
        "values": value_tables(src, keymap),
        "constants": constant_groups(src),
        "queries": query_bodies(fns),
    }


def fields_of(a: dict) -> set:
    return {f for m in a["messages"].values() for f in m if not f.startswith("(")}


def write_type(t: str, analyses: list[tuple[int, dict]]) -> str:
    analyses.sort(key=lambda x: x[0])
    ver, latest = analyses[-1]
    L = [f"# Toshiba IoLIFE type 0x{t}: {TYPE_NAMES.get(t, 'unknown')}", "",
         "Unofficial; not affiliated with Toshiba Lifestyle or Midea.", "",
         TESTED.get(t, "**Untested on real hardware.** Everything below comes from the app's decoder "
                       "tables. Corrections from owners are welcome."), "",
         f"Derived from the app's decoder versions {', '.join(str(v) for v, _ in analyses)}; tables describe "
         f"**version {ver}** (see the version table at the end).", "",
         "Frames are `55 AA CC 33` UART frames sent through the IoLIFE cloud relay "
         "(see [docs/cloud-api.md](../docs/cloud-api.md)). `b[n]` is byte n of the body, after the 16-byte "
         "header; `body id` is b[0]. `type` is the frame's message type: 0x02 control, 0x03 query "
         "(replies come back as 0x8002 / 0x8003); 0x04, 0x05, 0x06 and 0x0A appear to be "
         "appliance-initiated (unconfirmed).", ""]
    if t in NOTES:
        L += ["## Notes", "", NOTES[t], ""]
    if latest["queries"]:
        L += ["## Status query", "", *[f"- {q}" for q in latest["queries"]], "- message type 0x0003", ""]
    L += ["## Message layouts", ""]
    shown: list[tuple[str, OrderedDict]] = []
    for mk, fields in latest["messages"].items():
        if "0xB5" in mk:  # 0xB5 entries have no result byte: value starts one byte earlier
            fields = OrderedDict((f, [(re.sub(r"value\[(-?\d+)\]", lambda m: f"value[{int(m.group(1)) + 1}]", e), c)
                                      for e, c in ex]) for f, ex in fields.items())
        L += [f"### {mk}", ""]
        same = next((k for k, f in shown if f == fields), None)
        if same:
            L += [f"Same layout as **{same}**.", ""]
            continue
        shown.append((mk, fields))
        L += ["| field | bytes / formula | condition |", "|---|---|---|"]
        for f, exprs in fields.items():
            for expr, cond in exprs[:3]:
                L.append(f"| {f} | `{expr}` | {('`' + cond + '`') if cond else ''} |")
        L.append("")
    if latest["values"] or latest["constants"]:
        L += ["## Value names", ""]
        for prop, pairs in latest["values"].items():
            shown_v = ", ".join(f"`{n if isinstance(n, str) else hex(n)}`={v}" for n, v in pairs)
            L += [f"- **{prop}**: {shown_v}"]
        for g, pairs in latest["constants"].items():
            L += [f"- **{g}**: " + ", ".join(f"`{hex(n)}`={v}" for n, v in pairs)]
        L.append("")
    L += ["## Version differences (parsed fields)", "", "| version | added | removed |", "|---|---|---|"]
    prev = None
    for v, a in analyses:
        cur = fields_of(a)
        if prev is None:
            L.append(f"| {v} | (baseline: {len(cur)} fields) | |")
        else:
            add, rem = sorted(cur - prev), sorted(prev - cur)
            L.append(f"| {v} | {', '.join(add) or '-'} | {', '.join(rem) or '-'} |")
        prev = cur
    L += ["", "Field positions stay the same across versions; newer versions add fields and values and "
          "sometimes widen a bit mask. When in doubt, decode with the newest table.", ""]
    (OUT / f"{t}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    state = "tested (two models)" if t == "DB" else "partly cross-checked" if t == "AC" else "untested"
    return (f"| 0x{t} | {TYPE_NAMES.get(t, '?')} | {', '.join(str(v) for v, _ in analyses)} | "
            f"{len(fields_of(latest))} | {state} | [{t}.md]({t}.md) |")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for p in sorted(SRC.glob("T_0008_*_*.lua")):
        _, _, t, v = p.stem.split("_")
        groups[t].append((int(v), analyse(p)))
    if not groups:
        sys.exit(f"no T_0008_*_*.lua files in {SRC}")
    rows = [write_type(t, a) for t, a in sorted(groups.items())]
    idx = ["# Toshiba IoLIFE appliance field maps", "",
           "Unofficial; not affiliated with Toshiba Lifestyle or Midea.", "",
           "One page per appliance type. The tables are my own description of the data format, derived by "
           "analysing the decoders that ship with the IoLIFE Android app (see "
           "[how the specs were made](../docs/how-the-specs-were-made.md)). No Toshiba code is included.", "",
           "**I have tested only one appliance, a TW-127XP4L drum washer-dryer, because it is the only one "
           "I have** (see [the washer guide](../docs/washer-0xDB.md)); another owner confirmed the same "
           "layout on a TW-127XP2R. The AC base layout also matches "
           "another project's hardware-tested table. Everything else is untested; corrections from owners "
           "are welcome.", "",
           "| type | appliance | app decoder versions | fields (latest) | status | spec |",
           "|---|---|---|---|---|---|", *rows, ""]
    (OUT / "README.md").write_text("\n".join(idx), encoding="utf-8")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
