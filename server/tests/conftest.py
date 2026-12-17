import sys
from pathlib import Path

import pytest

# Make server/ importable (app.py, db.py) when tests run from this folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app  # noqa: E402


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "test.db")
    app.config["TESTING"] = True
    return app.test_client()
