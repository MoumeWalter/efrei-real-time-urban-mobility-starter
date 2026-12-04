from cassandra.cluster import Cluster
from cassandra.io.asyncioreactor import AsyncioConnection

_cluster = None
_session = None


def get_session():
    global _cluster, _session
    if _session is None:
        _cluster = Cluster(
            ["127.0.0.1"],
            connection_class=AsyncioConnection,
        )
        _session = _cluster.connect("mobility")
    return _cluster, _session


def run_query(cql: str, params: tuple = ()) -> list[dict]:
    cluster, session = get_session()
    rows = session.execute(cql, params)
    return [
        dict(r._asdict()) if hasattr(r, "_asdict") else dict(r)
        for r in rows
    ]