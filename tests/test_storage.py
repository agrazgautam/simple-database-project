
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


