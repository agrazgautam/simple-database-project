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


def test_recovery_of_updated_value(tmp_path):
    filename = tmp_path / "data.db"

    db = DatabaseEngine(filename)

    db.set("name", "Agraj")
    db.set("name", "Gautam")

    db.close()

    db = DatabaseEngine(filename)

    assert db.get("name") == "Gautam"
    assert len(db.index.entries) == 1

    db.close()


def test_recovery_of_deleted_key(tmp_path):
    filename = tmp_path / "data.db"

    db = DatabaseEngine(filename)

    db.set("name", "Agraj")
    db.delete("name")

    db.close()

    db = DatabaseEngine(filename)

    assert db.get("name") is None
    assert db.exists("name") is False

    db.close()


def test_empty_database_recovery(tmp_path):
    filename = tmp_path / "data.db"

    db = DatabaseEngine(filename)
    db.close()

    db = DatabaseEngine(filename)

    assert db.index.entries == []

    db.close()


def test_recovery_from_incomplete_final_record(tmp_path):
    filename = tmp_path / "data.db"

    db = DatabaseEngine(filename)

    db.set("name", "Agraj")
    db.close()

    # Simulate an interrupted write.
    with open(filename, "ab") as database_file:
        database_file.write(b'["SET", "city", "Den')

    db = DatabaseEngine(filename)

    assert db.get("name") == "Agraj"
    assert db.get("city") is None

    db.close()


def test_unicode_persistence(tmp_path):
    filename = tmp_path / "data.db"

    db = DatabaseEngine(filename)

    db.set("greeting", "नमस्ते")
    db.close()

    db = DatabaseEngine(filename)

    # The following unicode word is greeting word in Nepalese
    assert db.get("greeting") == "नमस्ते"

    db.close()
    



def test_mset_multiple_pairs(database):
    database.mset([
        ("name", "Agraj"),
        ("city", "Denton"),
        ("age", "22")
    ])

    assert database.get("name") == "Agraj"
    assert database.get("city") == "Denton"
    assert database.get("age") == "22"


def test_mset_updates_existing_keys(database):
    database.set("name", "Old")
    database.mset([
        ("name", "Agraj"),
        ("city", "Denton")
    ])

    assert database.get("name") == "Agraj"
    assert database.get("city") == "Denton"
    assert len(database.index.entries) == 2


def test_mget_multiple_keys(database):
    database.set("name", "Agraj")
    database.set("city", "Denton")

    assert database.mget(["name", "city"]) == [
        "Agraj",
        "Denton"
    ]


def test_mget_missing_keys(database):
    database.set("name", "Agraj")

    assert database.mget(["name", "unknown"]) == [
        "Agraj",
        None
    ]


def test_mget_preserves_requested_order(database):
    database.set("first", "A")
    database.set("second", "B")
    database.set("third", "C")

    assert database.mget(["third", "first", "second"]) == [
        "C",
        "A",
        "B"
    ]


def test_mset_recovery_after_restart(tmp_path):
    filename = tmp_path / "data.db"

    db = DatabaseEngine(filename)

    db.mset([
        ("name", "Agraj"),
        ("city", "Denton"),
        ("age", "22")
    ])

    db.close()

    db = DatabaseEngine(filename)

    assert db.mget(["name", "city", "age"]) == [
        "Agraj",
        "Denton",
        "22"
    ]

    db.close()


def test_mset_empty_pairs(database):
    with pytest.raises(ValueError):
        database.mset([])



def test_range_keys(database):
    database.set("grape", "purple")
    database.set("apple", "red")
    database.set("cherry", "red")
    database.set("banana", "yellow")

    assert database.range_keys("banana", "grape") == [
        "banana",
        "cherry",
        "grape",
    ]


def test_range_keys_open_start(database):
    database.set("apple", "red")
    database.set("banana", "yellow")
    database.set("cherry", "red")

    assert database.range_keys("", "banana") == [
        "apple",
        "banana",
    ]


def test_range_keys_open_end(database):
    database.set("apple", "red")
    database.set("banana", "yellow")
    database.set("cherry", "red")

    assert database.range_keys("banana", "") == [
        "banana",
        "cherry",
    ]


def test_range_keys_empty_database(database):
    assert database.range_keys("", "") == []

