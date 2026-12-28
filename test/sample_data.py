"""Synthetic activities for tests and for samples/.

The route is an invented loop (no real person's data). Run this file to
regenerate samples/sample.gpx and samples/sample.fit:

    python tests/sample_data.py
"""

import math
import os
from datetime import datetime, timedelta, timezone

from fit_writer import write_fit

START = datetime(2026, 5, 17, 7, 30, tzinfo=timezone.utc)
POINTS = 360
STEP_S = 5  # one point every 5 seconds -> 30 minutes


def track():
    """(time, lat, lon, ele, hr, cadence, power) for an invented ~6.3 km loop."""
    out = []
    for i in range(POINTS):
        a = i / POINTS * 2 * math.pi
        out.append((START + timedelta(seconds=STEP_S * i),
                    45.0 + 0.009 * math.sin(a),
                    5.0 + 0.0125 * math.cos(a) + 0.004 * math.sin(3 * a),
                    200 + 25 * math.sin(a) + 10 * math.sin(2 * a),
                    140 + (i % 20), 84, 0))
    return out


def gpx_text(name="Sample loop", sport="running"):
    rows = []
    for t, lat, lon, ele, hr, cad, _ in track():
        rows.append(
            f'<trkpt lat="{lat:.6f}" lon="{lon:.6f}"><ele>{ele:.1f}</ele>'
            f'<time>{t.strftime("%Y-%m-%dT%H:%M:%SZ")}</time>'
            f'<extensions><gpxtpx:TrackPointExtension><gpxtpx:hr>{hr}</gpxtpx:hr>'
            f'<gpxtpx:cad>{cad}</gpxtpx:cad></gpxtpx:TrackPointExtension></extensions></trkpt>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<gpx version="1.1" creator="SessionStats sample" xmlns="http://www.topografix.com/GPX/1/1" '
            'xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1">\n'
            f'<trk><name>{name}</name><type>{sport}</type><trkseg>\n' + "\n".join(rows) +
            '\n</trkseg></trk>\n</gpx>\n')


def write_samples(folder):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "sample.gpx"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(gpx_text())
    write_fit(os.path.join(folder, "sample.fit"), [(t, la, lo, e, hr, cad, 230) for t, la, lo, e, hr, cad, _ in track()])


if __name__ == "__main__":
    write_samples(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "samples"))
