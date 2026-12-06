import os

from cassandra.cluster import Cluster

_cluster = None
_session = None


def get_session():
    global _cluster, _session
    hosts = os.getenv("CASSANDRA_HOSTS", "localhost").split(",")
    port = int(os.getenv("CASSANDRA_PORT", "9042"))
    keyspace = os.getenv("CASSANDRA_KEYSPACE", "mobility")
    if _cluster is None:
        _cluster = Cluster(hosts, port=port)
        _session = _cluster.connect(keyspace)
    return _cluster, _session

def run_query(cql: str, params: tuple = ()) -> list[dict]:
    cluster, session = get_session()
    rows = session.execute(cql, params)
    return [
        dict(r._asdict()) if hasattr(r, "_asdict") else dict(r)
        for r in rows
    ]