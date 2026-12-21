"""Minimal client for a cellxgene v1 server (COVID Tissue Atlas heart, CZ Biohub)."""

import json
import subprocess
from urllib.parse import quote

import flatbuffers
import numpy as np
from flatbuffers import table, number_types as N

BASE = "https://cta.ds.czbiohub.org/heart/api/v0.2"


def _get(path):
    return subprocess.run(
        ["curl", "-sL", "-m", "300", "-H", "Accept: application/octet-stream", BASE + path],
        capture_output=True,
        check=True,
    ).stdout


def _field(record, slot):
    return record.Offset(4 + 2 * slot)


def _typed(record, type_slot, value_slot):
    offset = _field(record, value_slot)
    if not offset:
        return None
    values = table.Table(record.Bytes, 0)
    record.Union(values, offset)
    vector = _field(values, 0)
    if not vector:
        return np.array([])

    tag = record.GetSlot(4 + 2 * type_slot, 0, N.Uint8Flags)
    start = values.Vector(vector)
    count = values.VectorLen(vector)
    if tag == 5:
        return json.loads(values.Bytes[start : start + count])
    dtype = {1: np.float32, 2: np.int32, 3: np.uint32, 4: np.float64}[tag]
    return np.frombuffer(values.Bytes, dtype=dtype, count=count, offset=start)


def decode(buf):
    """Read the column vectors and optional index from a cellxgene matrix."""
    buf = bytes(buf)
    root = flatbuffers.encode.Get(N.UOffsetTFlags.packer_type, buf, 0)
    matrix = table.Table(buf, root)
    columns = _field(matrix, 2)
    start = matrix.Vector(columns)
    result = []
    for i in range(matrix.VectorLen(columns)):
        column = table.Table(buf, matrix.Indirect(start + 4 * i))
        result.append(_typed(column, 0, 1))
    return result, _typed(matrix, 3, 4)


def _annotation(axis, name):
    columns, _ = decode(_get(f"/annotations/{axis}?annotation-name={quote(name)}"))
    return columns[0]


def obs(name):
    return _annotation("obs", name)


def var(name):
    return _annotation("var", name)


def genes(names):
    query = "&".join("var:name_0=" + quote(name) for name in names)
    return decode(_get("/data/var?" + query))
