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


def test_range_keys_inclusive():
    index = DatabaseIndex()

    index.set("grape", "purple")
    index.set("apple", "red")
    index.set("cherry", "red")
    index.set("banana", "yellow")

    assert index.range_keys("banana", "grape") == [
        "banana",
        "cherry",
        "grape",
    ]


def test_range_keys_open_start():
    index = DatabaseIndex()

    index.set("apple", "red")
    index.set("banana", "yellow")
    index.set("cherry", "red")

    assert index.range_keys("", "banana") == [
        "apple",
        "banana",
    ]


def test_range_keys_open_end():
    index = DatabaseIndex()

    index.set("apple", "red")
    index.set("banana", "yellow")
    index.set("cherry", "red")

    assert index.range_keys("banana", "") == [
        "banana",
        "cherry",
    ]


def test_range_keys_no_matches():
    index = DatabaseIndex()

    index.set("apple", "red")
    index.set("banana", "yellow")

    assert index.range_keys("cat", "dog") == []


def test_range_keys_sorted_independently_of_insertion_order():
    index = DatabaseIndex()

    index.set("zebra", "1")
    index.set("apple", "2")
    index.set("mango", "3")

    assert index.range_keys("", "") == [
        "apple",
        "mango",
        "zebra",
    ]