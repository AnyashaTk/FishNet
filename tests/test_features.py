import pandas as pd
import pytest

from fishnet.features import extract_features
from fishnet.preprocessing import prepare_points


def points():
    return pd.DataFrame(
        [
            (1, 10, "00:00:10", 0.0, 1.0, 1.0, 2.0, 0),
            (1, 10, "00:00:00", 0.0, 0.0, 359.0, 2.0, 0),
            (1, 11, "00:00:00", 100.0, 100.0, 511.0, None, 1),
            (2, 10, "00:00:00", -3.0, -4.0, 10.0, 4.0, 0),
            (2, 10, "00:00:00", -3.0, -3.0, 10.0, 4.0, 0),
        ],
        columns=[
            "ship",
            "record",
            "time",
            "latitude",
            "longitude",
            "course",
            "velocity",
            "sure_tral",
        ],
    )


def test_sorted_and_grouped():
    result = extract_features(points()).set_index(["ship", "record"])
    assert len(result) == 3
    assert result.loc[(1, 10), "path_length"] == pytest.approx(1)
    assert result.loc[(1, 10), "coord_rate_mean"] == pytest.approx(0.1)
    assert result.loc[(1, 10), "turn_mean"] == pytest.approx(2)
    assert result.loc[(1, 11), "path_length"] == 0
    assert result.loc[(2, 10), "coord_rate_mean"] == 0
    assert result.loc[(1, 11), "velocity_observed"] == 0


def test_target_is_optional_and_not_a_feature():
    a = extract_features(points()).drop(columns="sure_tral")
    b = extract_features(points().drop(columns="sure_tral"))
    pd.testing.assert_frame_equal(a, b)


def test_invalid_time():
    data = points()
    data.loc[0, "time"] = "29:00:00"
    with pytest.raises(ValueError, match="HH:MM:SS"):
        prepare_points(data)


def test_mixed_labels():
    data = points()
    data.loc[0, "sure_tral"] = 1
    with pytest.raises(ValueError, match="Mixed labels"):
        prepare_points(data)


def test_missing_column():
    with pytest.raises(ValueError, match="Missing columns"):
        extract_features(points().drop(columns="longitude"))
