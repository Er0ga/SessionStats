"""Minimal FIT file writer, only for generating test fixtures."""
import struct
from datetime import datetime, timezone

_CRC_TABLE = [0x0000, 0xCC01, 0xD801, 0x1400, 0xF001, 0x3C00, 0x2800, 0xE401,
              0xA001, 0x6C00, 0x7800, 0xB401, 0x5000, 0x9C01, 0x8801, 0x4400]
_FIT_EPOCH = datetime(1989, 12, 31, tzinfo=timezone.utc)


def _crc(data, crc=0):
    for byte in data:
        tmp = _CRC_TABLE[crc & 0xF]
        crc = (crc >> 4) & 0x0FFF
        crc = crc ^ tmp ^ _CRC_TABLE[byte & 0xF]
        tmp = _CRC_TABLE[crc & 0xF]
        crc = (crc >> 4) & 0x0FFF
        crc = crc ^ tmp ^ _CRC_TABLE[(byte >> 4) & 0xF]
    return crc


# (field number, struct format, FIT base type)
_FILE_ID = (0, [(0, "B", 0x00), (1, "H", 0x84), (4, "I", 0x86)])
_RECORD = (20, [(253, "I", 0x86), (0, "i", 0x85), (1, "i", 0x85),
                (78, "I", 0x86), (3, "B", 0x02), (4, "B", 0x02), (7, "H", 0x84)])
_SESSION = (18, [(5, "B", 0x00)])
_SPORTS = {"running": 1, "cycling": 2, "walking": 11, "hiking": 17}


def _definition(local, msg):
    num, fields = msg
    out = struct.pack("<BBBHB", 0x40 | local, 0, 0, num, len(fields))
    for fnum, fmt, base in fields:
        out += struct.pack("<BBB", fnum, struct.calcsize(fmt), base)
    return out


def _data(local, msg, values):
    fmt = "<B" + "".join(f[1] for f in msg[1])
    return struct.pack(fmt, local, *values)


def _ts(dt):
    return int((dt - _FIT_EPOCH).total_seconds())


def write_fit(path, points, sport="running"):
    """points: list of (datetime, lat, lon, ele_m, hr, cadence, power)."""
    body = _definition(0, _FILE_ID) + _data(0, _FILE_ID, [4, 255, _ts(points[0][0])])
    body += _definition(1, _RECORD)
    for dt, lat, lon, ele, hr, cad, pwr in points:
        body += _data(1, _RECORD, [_ts(dt), round(lat / 180.0 * 2 ** 31),
                                   round(lon / 180.0 * 2 ** 31),
                                   round((ele + 500) * 5), hr, cad, pwr])
    body += _definition(2, _SESSION) + _data(2, _SESSION, [_SPORTS.get(sport, 0)])
    header = struct.pack("<BBHI4s", 14, 0x20, 2132, len(body), b".FIT")
    header += struct.pack("<H", _crc(header))
    content = header + body
    with open(path, "wb") as fh:
        fh.write(content + struct.pack("<H", _crc(content)))
