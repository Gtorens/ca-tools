import hashlib, os
from pathlib import Path
def record(folder, raw, metadata):
    if hashlib.sha256(raw).hexdigest() == os.environ['CA_EXPECTED_SHA']:
        Path(os.environ['CA_OUTPUT']).write_bytes(raw)
