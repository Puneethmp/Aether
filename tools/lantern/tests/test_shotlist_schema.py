from lantern.models import ShotList


def test_shotlist_accepts_list() -> None:
    payload = [
        {"clip_id": "shot1", "start_s": 0.0},
        {"clip_id": "shot2", "start_s": 4.5},
    ]
    shotlist = ShotList.model_validate(payload)
    assert len(shotlist.items) == 2
    assert shotlist.items[0].clip_id == "shot1"


def test_shotlist_rejects_decreasing_start_times() -> None:
    payload = [
        {"clip_id": "shot1", "start_s": 3.0},
        {"clip_id": "shot2", "start_s": 2.0},
    ]
    try:
        ShotList.model_validate(payload)
        assert False, "Expected validation error"
    except ValueError:
        pass
