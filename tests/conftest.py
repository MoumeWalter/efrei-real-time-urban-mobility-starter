import sys
from unittest.mock import MagicMock

for name in ("cassandra", "cassandra.cluster", "cassandra.query"):
    sys.modules[name] = MagicMock()