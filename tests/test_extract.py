import pytest
from data_pipeline import extract
from starter.api.dott_api import GBFSError


def test_retry_then_success():
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise GBFSError("boom")
        return [1]

    assert extract.with_retries(flaky, sleep=lambda s: None) == [1]
    assert calls["n"] == 3


def test_retry_exhausted():
    def fail():
        raise GBFSError("down")

    with pytest.raises(GBFSError):
        extract.with_retries(fail, attempts=2, sleep=lambda s: None)