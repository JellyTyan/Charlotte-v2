from modules.services.youtube.utils import parse_time_range


def test_seconds_unchanged():
    assert parse_time_range("01:20-02:45") == ("00:01:20", "00:02:45", 80, 165)
    assert parse_time_range("90-165") == ("00:01:30", "00:02:45", 90, 165)
    assert parse_time_range("1:00:05 to 1:00:10") == ("01:00:05", "01:00:10", 3605, 3610)
    assert parse_time_range("1:20 - inf") == ("00:01:20", "inf", 80, -1)


def test_milliseconds_after_comma_or_dot():
    assert parse_time_range("1:20,5-1:22,250") == ("00:01:20.500", "00:01:22.250", 80.5, 82.25)
    assert parse_time_range("90.05-91") == ("00:01:30.050", "00:01:31", 90.05, 91)
    assert parse_time_range("0,1 – 0,9") == ("00:00:00.100", "00:00:00.900", 0.1, 0.9)


def test_invalid():
    for bad in ("1:20", "1:60-2:00", "2:00-1:00", "1:20,5-1:20,5", "1:20,1234-2:00", "abc-def", "1,-2"):
        assert parse_time_range(bad) is None, bad
