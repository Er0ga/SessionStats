import datetime
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

import activity  # noqa: E402

SAMPLE = os.path.join(ROOT, "samples", "sample.gpx")


def test_sample_gpx():
    a = activity.load_activity(SAMPLE)
    assert a["filename"] == "sample.gpx"
    assert a["sport"] == "run"
    assert a["distance_m"] == pytest.approx(6980, rel=0.01)
    assert a["elapsed_s"] == 359 * 5
    assert a["avg_hr"] == pytest.approx(149.5, abs=0.5)
    assert a["available"] == ["distance", "time", "pace", "speed", "elevation", "hr"]


def test_route_without_times():
    gpx = (b'<gpx version="1.1" xmlns="http://www.topografix.com/GPX/1/1"><rte>'
           b'<rtept lat="45.0" lon="5.0"/><rtept lat="45.01" lon="5.0"/></rte></gpx>')
    a = activity.parse_gpx(gpx)
    assert a["available"] == ["distance"]


@pytest.mark.parametrize("data", [b"not xml", b'<gpx version="1.1" xmlns="http://www.topografix.com/GPX/1/1"/>'],
                         ids=["broken", "empty"])
def test_bad_files(data):
    with pytest.raises(activity.ActivityError):
        activity.parse_gpx(data)


def test_bad_fit_file():
    with pytest.raises(activity.ActivityError):
        activity.parse_fit(b"not a fit file")


class _FakeFitMessage:
    def __init__(self, values):
        self._values = values

    def get_value(self, name):
        return self._values.get(name)


class _FakeFitFile:
    RECORDS = [
        {"position_lat": int(45.0 / activity.FIT_SEMICIRCLE_TO_DEGREE),
         "position_long": int(5.0 / activity.FIT_SEMICIRCLE_TO_DEGREE),
         "altitude": 100.0, "heart_rate": 140,
         "timestamp": datetime.datetime(2024, 1, 1, 8, 0, 0)},
        {"position_lat": int(45.01 / activity.FIT_SEMICIRCLE_TO_DEGREE),
         "position_long": int(5.0 / activity.FIT_SEMICIRCLE_TO_DEGREE),
         "altitude": 110.0, "heart_rate": 150,
         "timestamp": datetime.datetime(2024, 1, 1, 8, 5, 0)},
    ]

    def __init__(self, _stream):
        pass

    def get_messages(self, name):
        if name == "record":
            return [_FakeFitMessage(r) for r in self.RECORDS]
        if name == "session":
            return [_FakeFitMessage({"sport": "running"})]
        return []


def test_fit_activity(monkeypatch):
    monkeypatch.setattr(activity.fitparse, "FitFile", _FakeFitFile)
    a = activity.parse_fit(b"irrelevant, FitFile is mocked")
    assert a["sport"] == "run"
    assert a["elapsed_s"] == 300
    assert a["avg_hr"] == 145
    assert a["elev_gain_m"] == pytest.approx(10.0)
    assert a["available"] == ["distance", "time", "pace", "speed", "elevation", "hr"]
