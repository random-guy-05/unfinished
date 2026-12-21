"""Minimal client for a cellxgene v1 server (COVID Tissue Atlas heart, CZ Biohub)."""

import flatbuffers, numpy as np, json, subprocess, urllib.parse
from flatbuffers import table, number_types as N

BASE = "https://cta.ds.czbiohub.org/heart/api/v0.2"


def _get(path):
    return subprocess.run(
        ["curl", "-sL", "-m", "300", "-H", "Accept: application/octet-stream", BASE + path],
        capture_output=True,
        check=True,
    ).stdout


def _tab(buf, pos):
    t = table.Table(buf, pos)
    return t


def _field_off(t, slot):
    return t.Offset(4 + 2 * slot)


def _typed(t, type_slot, val_slot):
    o = _field_off(t, type_slot)
    ty = t.Get(N.Uint8Flags, o + t.Pos) if o else 0
    o2 = _field_off(t, val_slot)
    if not o2:
        return None
    sub = table.Table(t.Bytes, 0)
    t.Union(sub, o2)
    o3 = sub.Offset(4)
    if not o3:
        return np.array([])
    n = sub.VectorLen(o3)
    start = sub.Vector(o3)
    dt = {1: np.float32, 2: np.int32, 3: np.uint32, 4: np.float64, 5: np.uint8}[ty]
    arr = np.frombuffer(bytes(sub.Bytes[start : start + n * np.dtype(dt).itemsize]), dtype=dt)
    return json.loads(arr.tobytes().decode()) if ty == 5 else arr


def decode(buf):
    buf = bytearray(buf)
    root = flatbuffers.encode.Get(N.UOffsetTFlags.packer_type, buf, 0)
    m = table.Table(buf, root)
    o = _field_off(m, 2)
    cols = []
    n = m.VectorLen(o)
    vec = m.Vector(o)
    for i in range(n):
        cpos = m.Indirect(vec + 4 * i)
        c = table.Table(buf, cpos)
        cols.append(_typed(c, 0, 1))
    idx = _typed(m, 3, 4)
    return cols, idx


def obs(name):
    return decode(_get("/annotations/obs?annotation-name=" + urllib.parse.quote(name)))[0][0]


def genes(names):
    q = "&".join("var:name_0=" + urllib.parse.quote(g) for g in names)
    cols, idx = decode(_get("/data/var?" + q))
    return cols, idx


def var(name):
    return decode(_get("/annotations/var?annotation-name=" + urllib.parse.quote(name)))[0][0]
