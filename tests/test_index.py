'''
test_index.py
tests for index.py
'''

import time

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
        "END"
    ]


def test_range_keys_open_start():
    index = DatabaseIndex()

    index.set("apple", "red")
    index.set("banana", "yellow")
    index.set("cherry", "red")

    assert index.range_keys("", "banana") == [
        "apple",
        "banana",
        'END'
    ]


def test_range_keys_open_end():
    index = DatabaseIndex()

    index.set("apple", "red")
    index.set("banana", "yellow")
    index.set("cherry", "red")

    assert index.range_keys("banana", "") == [
        "banana",
        "cherry",
        'END'
    ]


def test_range_keys_no_matches():
    index = DatabaseIndex()

    index.set("apple", "red")
    index.set("banana", "yellow")

    assert index.range_keys("cat", "dog") == ['END']


def test_range_keys_sorted_independently_of_insertion_order():
    index = DatabaseIndex()

    index.set("zebra", "1")
    index.set("apple", "2")
    index.set("mango", "3")

    assert index.range_keys("", "") == [
        "apple",
        "mango",
        "zebra",
        'END'
    ]



def test_set_expiration(index):
    index.set("name", "Agraj")

    expiration = time.time() + 60

    assert index.set_expiration("name", expiration) is True



def test_set_expiration_missing_key(index):
    assert index.set_expiration("missing", time.time() + 60) is False


def test_ttl_without_expiration(index):
    index.set("name", "Agraj")

    assert index.ttl("name") == -1


def test_ttl_missing_key(index):
    assert index.ttl("missing") == -2


def test_ttl_with_expiration(index):
    index.set("name", "Agraj")
    index.set_expiration("name", time.time() + 60)

    ttl = index.ttl("name")

    assert 0 <= ttl <= 60


def test_expired_key_is_removed(index):
    index.set("name", "Agraj")
    index.set_expiration("name", time.time() - 1)

    assert index.get("name") is None
    assert index.exists("name") is False
    assert index.ttl("name") == -2



def test_overwriting_key_clears_expiration(index):
    index.set("name", "Agraj")
    index.set_expiration("name", time.time() + 60)

    index.set("name", "Gautam")

    assert index.get("name") == "Gautam"
    assert index.ttl("name") == -1


def test_delete_clears_expiration(index):
    index.set("name", "Agraj")
    index.set_expiration("name", time.time() + 60)

    assert index.delete("name") is True
    assert index.ttl("name") == -2
    assert index.expirations == []



def test_hset_new_hash(index):
    assert index.hset("user:1", "name", "Agraj") == 1
    assert index.exists("user:1") is True



def test_hset_new_field(index):
    index.hset("user:1", "name", "Agraj")

    assert index.hset("user:1", "city", "Denton") == 1


def test_hset_updates_existing_field(index):
    index.hset("user:1", "name", "Agraj")

    assert index.hset("user:1", "name", "Gautam") == 0
    assert index.hget("user:1", "name") == "Gautam"


def test_hget_existing_field(index):
    index.hset("user:1", "name", "Agraj")

    assert index.hget("user:1", "name") == "Agraj"


def test_hget_missing_field(index):
    index.hset("user:1", "name", "Agraj")

    assert index.hget("user:1", "city") is None


def test_hget_missing_hash(index):
    assert index.hget("missing", "name") is None


def test_hgetall(index):
    index.hset("user:1", "name", "Agraj")
    index.hset("user:1", "city", "Denton")

    assert index.hgetall("user:1") == [
        ["name", "Agraj"],
        ["city", "Denton"],
    ]



def test_hgetall_missing_hash(index):
    assert index.hgetall("missing") == []


def test_set_clears_existing_hash(index):
    index.hset("user:1", "name", "Agraj")

    index.set("user:1", "regular value")

    assert index.hgetall("user:1") == []
    assert index.get("user:1") == "regular value"



def test_delete_clears_hash(index):
    index.hset("user:1", "name", "Agraj")

    assert index.delete("user:1") is True
    assert index.hgetall("user:1") == []
    assert index.exists("user:1") is False



def test_lpush(index):
    assert index.lpush("colors", ["red", "blue"]) == 2

    assert index.lrange("colors", 0, -1) == ["blue", "red"]


def test_rpush(index):
    assert index.rpush("colors", ["red", "blue"]) == 2

    assert index.lrange("colors", 0, -1) == ["red", "blue"]


def test_lpush_existing_list(index):
    index.rpush("colors", ["red", "blue"])

    assert index.lpush("colors", ["green"]) == 3

    assert index.lrange("colors", 0, -1) == [
        "green", "red", "blue"
    ]


def test_rpush_existing_list(index):
    index.rpush("colors", ["red", "blue"])

    assert index.rpush("colors", ["green"]) == 3

    assert index.lrange("colors", 0, -1) == [
        "red", "blue", "green"
    ]


def test_lpush_multiple_values(index):
    index.lpush("colors", ["red", "blue", "green"])

    assert index.lrange("colors", 0, -1) == [
        "green", "blue", "red"
    ]


def test_lrange_inclusive_indexes(index):
    index.rpush("numbers", ["one", "two", "three", "four"])

    assert index.lrange("numbers", 1, 2) == ["two", "three"]


def test_lrange_negative_indexes(index):
    index.rpush("numbers", ["one", "two", "three", "four"])

    assert index.lrange("numbers", -2, -1) == ["three", "four"]


def test_lrange_missing_key(index):
    assert index.lrange("unknown", 0, -1) == []


def test_lrange_out_of_bounds(index):
    index.rpush("numbers", ["one", "two"])

    assert index.lrange("numbers", 5, 10) == []


def test_list_wrong_type(index):
    index.set("username", "Agraj")

    with pytest.raises(ValueError):
        index.lpush("username", ["Gautam"])

    with pytest.raises(ValueError):
        index.rpush("username", ["Gautam"])

    with pytest.raises(ValueError):
        index.lrange("username", 0, -1)


def test_set_overwrites_list(index):
    index.rpush("colors", ["red", "blue"])

    index.set("colors", "green")

    assert index.get("colors") == "green"

    with pytest.raises(ValueError):
        index.lrange("colors", 0, -1)


def test_delete_removes_list(index):
    index.rpush("colors", ["red", "blue"])

    assert index.delete("colors") is True
    assert index.lrange("colors", 0, -1) == []



def test_incr_existing_value(index):
    index.set("counter", "10")

    assert index.incr("counter") == 11
    assert index.get("counter") == "11"


def test_incr_missing_key(index):
    assert index.incr("counter") == 1
    assert index.get("counter") == "1"


def test_incr_multiple_times(index):
    index.set("counter", "0")

    assert index.incr("counter") == 1
    assert index.incr("counter") == 2
    assert index.incr("counter") == 3


def test_decr_existing_value(index):
    index.set("counter", "10")

    assert index.decr("counter") == 9
    assert index.get("counter") == "9"


def test_decr_missing_key(index):
    assert index.decr("counter") == -1
    assert index.get("counter") == "-1"


def test_decr_multiple_times(index):
    index.set("counter", "0")

    assert index.decr("counter") == -1
    assert index.decr("counter") == -2
    assert index.decr("counter") == -3


def test_incr_negative_value(index):
    index.set("counter", "-5")

    assert index.incr("counter") == -4


def test_decr_negative_value(index):
    index.set("counter", "-5")

    assert index.decr("counter") == -6


def test_incr_non_integer(index):
    index.set("name", "Agraj")

    with pytest.raises(ValueError):
        index.incr("name")


def test_decr_non_integer(index):
    index.set("name", "Agraj")

    with pytest.raises(ValueError):
        index.decr("name")



def test_incr_preserves_expiration(index):
    import time

    index.set("counter", "10")

    expiration = time.time() + 100
    index.set_expiration("counter", expiration)

    assert index.incr("counter") == 11

    assert index.ttl("counter") > 0

    for entry in index.expirations:
        if entry[0] == "counter":
            assert entry[1] == expiration
            break
    else:
        assert False, "Expiration metadata was removed."


def test_decr_preserves_expiration(index):
    import time

    index.set("counter", "10")

    expiration = time.time() + 100
    index.set_expiration("counter", expiration)

    assert index.decr("counter") == 9

    assert index.ttl("counter") > 0

    for entry in index.expirations:
        if entry[0] == "counter":
            assert entry[1] == expiration
            break
    else:
        assert False, "Expiration metadata was removed."


def test_incr_rejects_empty_hash(index):
    index.hset("user", "name", "Agraj")
    index.delete("user")

    # Create a hash with an empty field value.
    index.hset("user", "empty", "")

    with pytest.raises(ValueError):
        index.incr("user")


def test_incr_rejects_list(index):
    index.rpush("tasks", ["Study"])

    with pytest.raises(ValueError):
        index.incr("tasks")



def test_clear_removes_all_entries(index):
    index.set("name", "Agraj")
    index.set("age", "22")

    index.clear()

    assert index.get("name") is None
    assert index.get("age") is None
    assert index.entries == []


def test_clear_removes_expirations(index):
    index.set("name", "Agraj")
    index.set_expiration("name", 100)

    index.clear()

    assert index.expirations == []
    assert index.ttl("name") == -2


def test_clear_removes_hashes(index):
    index.hset("user:1", "name", "Agraj")

    index.clear()

    assert index.hget("user:1", "name") is None
    assert index.hashes == []


def test_clear_removes_lists(index):
    index.rpush("tasks", "task1")
    index.rpush("tasks", "task2")

    index.clear()

    assert index.lrange("tasks", 0, -1) == []
    assert index.lists == []


def test_clear_empty_index(index):
    index.clear()

    assert index.entries == []
    assert index.expirations == []
    assert index.hashes == []
    assert index.lists == []


def test_lpop(index):


    index.rpush("tasks", ["task1"])
    index.rpush("tasks", ["task2"])

    assert index.lpop("tasks") == "task1"
    assert index.lrange("tasks", 0, -1) == ["task2"]


def test_rpop(index):


    index.rpush("tasks", ["task1"])
    index.rpush("tasks", ["task2"])

    assert index.rpop("tasks") == "task2"
    assert index.lrange("tasks", 0, -1) == ["task1"]


def test_lpop_last_element(index):


    index.rpush("tasks", ["task1"])

    assert index.lpop("tasks") == "task1"
    assert index.lrange("tasks", 0, -1) == []


def test_rpop_last_element(index):

    index.rpush("tasks", ["task1"])

    assert index.rpop("tasks") == "task1"
    assert index.lrange("tasks", 0, -1) == []


def test_pop_nonexistent_list(index):


    assert index.lpop("missing") is None
    assert index.rpop("missing") is None
