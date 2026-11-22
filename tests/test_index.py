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
    '''test multiple keys and values'''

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



def test_exists(index):
    index.set("name", "Agraj")

    assert index.exists("name") is True
    assert index.exists("unknown") is False



def test_items(index):
    index.set("name", "Agraj")
    index.set("city", "Denton")

    result = index.items()

    assert result == [
        ("name", "Agraj"),
        ("city", "Denton")
    ]


def test_items_does_not_modify_index(index):
    index.set("name", "Agraj")

    result = index.items()
    result.clear()

    assert index.get("name") == "Agraj"



def test_delete_does_not_affect_other_entries(index):
    '''test delete'''
    index.set("name", "Agraj")
    index.set("city", "Denton")
    index.set("age", "22")

    index.delete("city")

    assert index.get("name") == "Agraj"
    assert index.get("city") is None
    assert index.get("age") == "22"
