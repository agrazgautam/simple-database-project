
import json

import pytest

from database.storage import Storage


@pytest.fixture
def storage(tmp_path):
    """Create a temporary database for each test."""

    filename = tmp_path / "data.db"
    instance = Storage(filename)

    yield instance

    instance.close()


def test_database_file_created(tmp_path):
    filename = tmp_path / "data.db"

    storage = Storage(filename)

    assert filename.exists()

    storage.close()


def test_append_single_record(storage):
    '''test append method'''
    storage.append(["SET", "name", "Agraj"])

    records = storage.replay()

    assert records == [
        ["SET", "name", "Agraj"]
    ]


def test_append_multiple_records(storage):
    """test multiple records"""
    storage.append_batch([
        ["SET", "name", "Agraj"],
        ["SET", "city", "Denton"]
    ])

    records = storage.replay()

    assert records == [
        ["SET", "name", "Agraj"],
        ["SET", "city", "Denton"]
    ]


def test_append_preserves_existing_records(storage):
    storage.append(["SET", "name", "Agraj"])
    storage.append(["SET", "city", "Denton"])

    records = storage.replay()

    assert len(records) == 2


def test_empty_replay(storage):
    assert storage.replay() == []


def test_invalid_record(storage):
    with pytest.raises(ValueError):
        storage.append("invalid")


def test_invalid_empty_record(storage):
    with pytest.raises(ValueError):
        storage.append([])


def test_append_empty_batch(storage):
    storage.append_batch([])

    assert storage.replay() == []



def test_unicode_values(storage):
    """
    test when values other than english is used
    the following word is greeting in Nepalese
    """

    storage.append(["SET", "greeting", "नमस्ते"])

    records = storage.replay()

    assert records == [
        ["SET", "greeting", "नमस्ते"]
    ]



def test_recovery_from_incomplete_record(tmp_path):

    filename = tmp_path / "data.db"

    storage = Storage(filename)
    storage.append(["SET", "name", "Agraj"])
    storage.close()

    # Simulate a crash during the next write.
    with open(filename, "ab") as database_file:
        database_file.write(b'["SET", "city", "Den')

    storage = Storage(filename)

    records = storage.replay()

    assert records == [
        ["SET", "name", "Agraj"]
    ]


    storage.close()

    # Confirm the incomplete record was removed.
    with open(filename, "rb") as database_file:
        content = database_file.read()

    assert content == b'["SET", "name", "Agraj"]\n'



def test_repair_missing_final_newline(tmp_path):

    filename = tmp_path / "data.db"

    with open(filename, "wb") as database_file:
        database_file.write(b'["SET", "name", "Agraj"]')

    storage = Storage(filename)

    assert storage.replay() == [
        ["SET", "name", "Agraj"]
    ]

    storage.append(["SET", "city", "Denton"])

    assert storage.replay() == [
        ["SET", "name", "Agraj"],
        ["SET", "city", "Denton"]
    ]

    storage.close()


def test_corrupted_complete_record_raises_error(tmp_path):
    """test for any corrupted records"""
    filename = tmp_path / "data.db"

    with open(filename, "wb") as database_file:
        database_file.write(b'["SET", "name", "Agraj"]\n')
        database_file.write(b'not-valid-json\n')

    storage = Storage(filename)

    with pytest.raises(ValueError, match="Corrupted database record"):
        storage.replay()

    storage.close()


def test_records_are_json_lines(storage):
    storage.append(["SET", "name", "Agraj"])
    storage.append(["SET", "city", "Denton"])

    storage.close()

    with open(storage.filename, "r", encoding="utf-8") as database_file:
        lines = database_file.readlines()

    assert len(lines) == 2

    assert json.loads(lines[0]) == ["SET", "name", "Agraj"]
    assert json.loads(lines[1]) == ["SET", "city", "Denton"]
    

