from unittest.mock import MagicMock, patch

from data_pipeline import load_cassandra as lc
from data_pipeline import run_etl
from tests.test_load_and_run import make_df


def test_write_snapshots_and_fleet():
    session = MagicMock()
    assert lc.write_snapshots(session, make_df()) == 1
    lc.write_fleet_snapshot(session, make_df())
    assert session.execute.call_count == 2


def test_write_empty():
    session = MagicMock()
    assert lc.write_snapshots(session, make_df().iloc[0:0]) == 0
    lc.write_fleet_snapshot(session, make_df().iloc[0:0])
    session.execute.assert_not_called()


def test_get_session():
    with patch.object(lc, "Cluster") as c:
        lc.get_session()
        c.return_value.connect.assert_called_once()


def test_save_history_ok_and_failure():
    cluster = MagicMock()
    with patch.object(run_etl, "get_session", return_value=(cluster, MagicMock())), \
         patch.object(run_etl, "write_snapshots"), patch.object(run_etl, "write_fleet_snapshot"):
        assert run_etl.save_history(make_df()) is True
    with patch.object(run_etl, "get_session", side_effect=Exception("down")):
        assert run_etl.save_history(make_df()) is False