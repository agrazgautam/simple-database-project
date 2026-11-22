'''
test_index.py
tests for index.py
'''

import pytest

from database.index import DatabaseIndex


@pytest.fixture
def index():
    return DatabaseIndex()


def test_initially_empty(index):
    assert index.entries == []


def test_set_and_get(index):
    index.set("name", "Agraj")

    assert index.get("name") == "Agraj"



def test_set_multiple_keys(index):

    index.set("name", "Agraj")
    index.set("city", "Denton")
    index.set("age", "22")

    assert index.get("name") == "Agraj"
    assert index.get("city") == "Denton"
    assert index.get("age") == "22"


def test_update_existing_key(index):

    index.set("name", "Agraj")
    index.set("name", "Gautam")

    assert index.get("name") == "Gautam"
    assert len(index.entries) == 1


def test_get_missing_key(index):
    assert index.get("unknown") is None


def test_delete_existing_key(index):
    index.set("name", "Agraj")

    result = index.delete("name")

    assert result is True
    assert index.get("name") is None


def test_delete_missing_key(index):
    result = index.delete("unknown")

    assert result is False


