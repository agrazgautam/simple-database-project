"""test_engine.py"""
import pytest

from database.engine import DatabaseEngine


@pytest.fixture
def database(tmp_path):
    """Create an isolated database for each test."""

    filename = tmp_path / "data.db"
    db = DatabaseEngine(filename)

    yield db

    db.close()


def test_set_and_get(database):
    database.set("name", "Agraj")

    assert database.get("name") == "Agraj"


def test_set_multiple_keys(database):
    database.set("name", "Agraj")
    database.set("city", "Denton")

    assert database.get("name") == "Agraj"
    assert database.get("city") == "Denton"


def test_update_existing_key(database):
    database.set("name", "Agraj")
    database.set("name", "Gautam")

    assert database.get("name") == "Gautam"
    assert len(database.index.entries) == 1


def test_get_missing_key(database):
    assert database.get("unknown") is None


def test_delete_existing_key(database):
    database.set("name", "Agraj")

    result = database.delete("name")

    assert result is True
    assert database.get("name") is None


def test_delete_missing_key(database):
    result = database.delete("unknown")

    assert result is False


def test_exists(database):
    database.set("name", "Agraj")

    assert database.exists("name") is True
    assert database.exists("unknown") is False


def test_last_write_wins(database):
    database.set("name", "First")
    database.set("name", "Second")
    database.set("name", "Third")

    assert database.get("name") == "Third"


def test_recovery_after_restart(tmp_path):
    filename = tmp_path / "data.db"

    # First database session.
    db = DatabaseEngine(filename)

    db.set("name", "Agraj")
    db.set("city", "Denton")
    db.close()

    # Second database session.
    db = DatabaseEngine(filename)

    assert db.get("name") == "Agraj"
    assert db.get("city") == "Denton"

    db.close()




