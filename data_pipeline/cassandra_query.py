from cassandra.cluster import Cluster

_cluster = None
_session = None


def get_session():
    global _cluster, _session
    if _session is None:
        _cluster = Cluster(["127.0.0.1"])
        _session = _cluster.connect("mobility")
    return _cluster, _session


def run_query(cql: str, params: tuple = ()) -> list[dict]:
    cluster, session = get_session()
    rows = session.execute(cql, params)
    return [
        dict(r._asdict()) if hasattr(r, "_asdict") else dict(r)
        for r in rows
    ]