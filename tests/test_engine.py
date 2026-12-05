"""test_engine.py"""
import time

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
        'END'
    ]


def test_range_keys_open_start(database):
    database.set("apple", "red")
    database.set("banana", "yellow")
    database.set("cherry", "red")

    assert database.range_keys("", "banana") == [
        "apple",
        "banana",
        'END'
    ]


def test_range_keys_open_end(database):
    database.set("apple", "red")
    database.set("banana", "yellow")
    database.set("cherry", "red")

    assert database.range_keys("banana", "") == [
        "banana",
        "cherry",
        'END'
    ]


def test_range_keys_empty_database(database):
    assert database.range_keys("", "") == ['END']



def test_expire_existing_key(tmp_path):
    database = DatabaseEngine(str(tmp_path / "expire.db"))

    try:
        database.set("name", "Agraj")

        assert database.expire("name", 60) is True
        assert database.ttl("name") >= 0
    finally:
        database.close()


def test_expire_missing_key(tmp_path):
    database = DatabaseEngine(str(tmp_path / "expire.db"))

    try:
        assert database.expire("missing", 60) is False
    finally:
        database.close()


def test_expiration_persists_after_restart(tmp_path):
    filename = str(tmp_path / "expire.db")

    database = DatabaseEngine(filename)
    database.set("name", "Agraj")
    database.expire("name", 3600)
    database.close()

    database = DatabaseEngine(filename)

    try:
        assert database.get("name") == "Agraj"
        assert database.ttl("name") > 0
    finally:
        database.close()


def test_expired_key_stays_expired_after_restart(tmp_path):
    filename = str(tmp_path / "expire.db")

    database = DatabaseEngine(filename)
    database.set("name", "Agraj")

    # Set an expiration timestamp that is already in the past.
    database.storage.append([
        "EXPIRE",
        "name",
        time.time() - 1
    ])

    database.close()

    database = DatabaseEngine(filename)

    try:
        assert database.get("name") is None
        assert database.ttl("name") == -2
    finally:
        database.close()


def test_multiple_expirations_recover_correctly(tmp_path):
    filename = str(tmp_path / "expire.db")

    database = DatabaseEngine(filename)
    database.set("session", "abc123")

    # Simulate an earlier expiration that has passed.
    database.storage.append([
        "EXPIRE",
        "session",
        time.time() - 100
    ])

    # A later expiration update extends the lifetime.
    database.storage.append([
        "EXPIRE",
        "session",
        time.time() + 3600
    ])

    database.close()

    database = DatabaseEngine(filename)

    try:
        assert database.get("session") == "abc123"
        assert database.ttl("session") > 0
    finally:
        database.close()


def test_set_overwrites_expiration_after_restart(tmp_path):
    filename = str(tmp_path / "expire.db")

    database = DatabaseEngine(filename)
    database.set("name", "Agraj")
    database.expire("name", 3600)
    database.set("name", "Gautam")
    database.close()

    database = DatabaseEngine(filename)

    try:
        assert database.get("name") == "Gautam"
        assert database.ttl("name") == -1
    finally:
        database.close()



def test_hset_new_hash(database):
    assert database.hset("user:1", "name", "Agraj") == 1
    assert database.hget("user:1", "name") == "Agraj"


def test_hset_new_field(database):
    database.hset("user:1", "name", "Agraj")

    assert database.hset("user:1", "city", "Denton") == 1


def test_hset_updates_existing_field(database):
    database.hset("user:1", "name", "Agraj")

    assert database.hset("user:1", "name", "Gautam") == 0
    assert database.hget("user:1", "name") == "Gautam"


def test_hget_missing_field(database):
    database.hset("user:1", "name", "Agraj")

    assert database.hget("user:1", "city") is None


def test_hget_missing_hash(database):
    assert database.hget("missing", "name") is None


def test_hgetall(database):
    database.hset("user:1", "name", "Agraj")
    database.hset("user:1", "city", "Denton")

    assert database.hgetall("user:1") == [
        ["name", "Agraj"],
        ["city", "Denton"],
    ]


def test_hgetall_missing_hash(database):
    assert database.hgetall("missing") == []


def test_hash_persistence_after_restart(tmp_path):
    filename = str(tmp_path / "hash.db")

    database = DatabaseEngine(filename)

    database.hset("user:1", "name", "Agraj")
    database.hset("user:1", "city", "Denton")
    database.hset("user:1", "age", "22")

    database.close()

    database = DatabaseEngine(filename)

    try:
        assert database.hget("user:1", "name") == "Agraj"

        assert database.hgetall("user:1") == [
            ["name", "Agraj"],
            ["city", "Denton"],
            ["age", "22"],
        ]
    finally:
        database.close()


def test_hash_update_persists_after_restart(tmp_path):
    filename = str(tmp_path / "hash.db")

    database = DatabaseEngine(filename)

    database.hset("user:1", "name", "Agraj")
    database.hset("user:1", "name", "Gautam")

    database.close()

    database = DatabaseEngine(filename)

    try:
        assert database.hget("user:1", "name") == "Gautam"
    finally:
        database.close()


def test_hset_rejects_normal_key(database):
    database.set("name", "Agraj")

    with pytest.raises(ValueError):
        database.hset("name", "first", "Agraj")

    assert database.get("name") == "Agraj"



def test_lpush(database):
    assert database.lpush("colors", ["red", "blue"]) == 2

    assert database.lrange("colors", 0, -1) == ["blue", "red"]


def test_rpush(database):
    assert database.rpush("colors", ["red", "blue"]) == 2

    assert database.lrange("colors", 0, -1) == ["red", "blue"]


def test_lpush_and_rpush(database):
    database.rpush("colors", ["red", "blue"])
    database.lpush("colors", ["green"])
    database.rpush("colors", ["yellow"])

    assert database.lrange("colors", 0, -1) == [
        "green", "red", "blue", "yellow"
    ]


def test_list_persistence(database, tmp_path):
    filename = str(tmp_path / "list_test.db")

    first_database = DatabaseEngine(filename)

    first_database.rpush("colors", ["red", "blue"])
    first_database.lpush("colors", ["green"])

    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.lrange("colors", 0, -1) == [
        "green", "red", "blue"
    ]

    second_database.close()


def test_list_update_persistence(database, tmp_path):
    filename = str(tmp_path / "list_update_test.db")

    first_database = DatabaseEngine(filename)

    first_database.rpush("numbers", ["one", "two"])
    first_database.rpush("numbers", ["three"])

    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.lrange("numbers", 0, -1) == [
        "one", "two", "three"
    ]

    second_database.close()


def test_lpush_wrong_type(database):
    database.set("username", "Agraj")

    with pytest.raises(ValueError):
        database.lpush("username", ["Gautam"])


def test_rpush_wrong_type(database):
    database.set("username", "Agraj")

    with pytest.raises(ValueError):
        database.rpush("username", ["Gautam"])


def test_lrange_wrong_type(database):
    database.set("username", "Agraj")

    with pytest.raises(ValueError):
        database.lrange("username", 0, -1)


def test_empty_lpush(database):
    with pytest.raises(ValueError):
        database.lpush("colors", [])


def test_empty_rpush(database):
    with pytest.raises(ValueError):
        database.rpush("colors", [])




def test_incr_existing_value(database):
    database.set("counter", "10")

    assert database.incr("counter") == 11
    assert database.get("counter") == "11"


def test_incr_missing_key(database):
    assert database.incr("counter") == 1
    assert database.get("counter") == "1"


def test_decr_existing_value(database):
    database.set("counter", "10")

    assert database.decr("counter") == 9
    assert database.get("counter") == "9"


def test_decr_missing_key(database):
    assert database.decr("counter") == -1
    assert database.get("counter") == "-1"


def test_incr_persistence(database, tmp_path):
    filename = str(tmp_path / "incr_test.db")

    first_database = DatabaseEngine(filename)

    first_database.set("counter", "10")
    first_database.incr("counter")
    first_database.incr("counter")

    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.get("counter") == "12"

    second_database.close()


def test_decr_persistence(database, tmp_path):
    filename = str(tmp_path / "decr_test.db")

    first_database = DatabaseEngine(filename)

    first_database.set("counter", "10")
    first_database.decr("counter")
    first_database.decr("counter")

    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.get("counter") == "8"

    second_database.close()


def test_incr_non_integer(database):
    database.set("name", "Agraj")

    with pytest.raises(ValueError):
        database.incr("name")


def test_decr_non_integer(database):
    database.set("name", "Agraj")

    with pytest.raises(ValueError):
        database.decr("name")


def test_incr_hash_wrong_type(database):
    database.hset("user:1", "name", "Agraj")

    with pytest.raises(ValueError):
        database.incr("user:1")


def test_incr_list_wrong_type(database):
    database.rpush("tasks", ["Study"])

    with pytest.raises(ValueError):
        database.incr("tasks")



def test_incr_preserves_ttl_after_restart(tmp_path):

    filename = str(tmp_path / "incr_ttl.db")

    first_database = DatabaseEngine(filename)

    first_database.set("counter", "10")
    first_database.expire("counter", 300)

    first_database.incr("counter")

    first_ttl = first_database.ttl("counter")

    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.get("counter") == "11"

    second_ttl = second_database.ttl("counter")

    assert second_ttl > 0
    assert second_ttl <= first_ttl

    second_database.close()


def test_decr_preserves_ttl_after_restart(tmp_path):
    filename = str(tmp_path / "decr_ttl.db")

    first_database = DatabaseEngine(filename)

    first_database.set("counter", "10")
    first_database.expire("counter", 300)

    first_database.decr("counter")

    first_ttl = first_database.ttl("counter")

    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.get("counter") == "9"

    second_ttl = second_database.ttl("counter")

    assert second_ttl > 0
    assert second_ttl <= first_ttl

    second_database.close()



def test_flushdb_removes_all_keys(database):
    database.set("name", "Agraj")
    database.set("age", "22")

    database.flushdb()

    assert database.get("name") is None
    assert database.get("age") is None


def test_flushdb_removes_hashes_and_lists(database):
    database.hset("user:1", "name", "Agraj")
    database.rpush("tasks", "task1")

    database.flushdb()

    assert database.hget("user:1", "name") is None
    assert database.lrange("tasks", 0, -1) == []


def test_flushdb_removes_expirations(database):
    database.set("session", "active")
    database.expire("session", 300)

    database.flushdb()

    assert database.get("session") is None
    assert database.ttl("session") == -2



def test_flushdb_persists_after_restart(tmp_path):
    filename = str(tmp_path / "flushdb.db")

    first_database = DatabaseEngine(filename)

    first_database.set("name", "Agraj")
    first_database.hset("user:1", "name", "Agraj")
    first_database.rpush("tasks", "task1")

    first_database.flushdb()
    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.get("name") is None
    assert second_database.hget("user:1", "name") is None
    assert second_database.lrange("tasks", 0, -1) == []

    second_database.close()



def test_database_works_after_flushdb(database):
    database.set("old_key", "old_value")

    database.flushdb()

    database.set("new_key", "new_value")

    assert database.get("old_key") is None
    assert database.get("new_key") == "new_value"


def test_begin_transaction(database):
    database.begin()

    assert database.transaction_active is True

    database.abort()


def test_abort_transaction(database):
    database.set("name", "Agraj")

    database.begin()
    database.set("name", "Changed")
    database.set("age", "22")

    database.abort()

    assert database.get("name") == "Agraj"
    assert database.get("age") is None
    assert database.transaction_active is False


def test_commit_transaction(database):
    database.begin()

    database.set("name", "Agraj")
    database.set("age", "22")

    database.commit()

    assert database.get("name") == "Agraj"
    assert database.get("age") == "22"
    assert database.transaction_active is False



def test_transaction_reads_own_writes(database):
    database.begin()

    database.set("name", "Agraj")

    assert database.get("name") == "Agraj"

    database.abort()




def test_commit_persists_after_restart(tmp_path):
    filename = str(tmp_path / "transaction.db")

    first_database = DatabaseEngine(filename)

    first_database.begin()
    first_database.set("name", "Agraj")
    first_database.set("age", "22")
    first_database.commit()

    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.get("name") == "Agraj"
    assert second_database.get("age") == "22"

    second_database.close()



def test_abort_does_not_persist_after_restart(tmp_path):
    filename = str(tmp_path / "abort.db")

    first_database = DatabaseEngine(filename)

    first_database.set("name", "Agraj")

    first_database.begin()
    first_database.set("name", "Changed")
    first_database.set("age", "22")
    first_database.abort()

    first_database.close()

    second_database = DatabaseEngine(filename)

    assert second_database.get("name") == "Agraj"
    assert second_database.get("age") is None

    second_database.close()


def test_nested_transaction_rejected(database):
    database.begin()

    try:
        database.begin()
        assert False, "Expected ValueError."
    except ValueError:
        pass

    database.abort()


def test_commit_without_transaction_rejected(database):
    try:
        database.commit()
        assert False, "Expected ValueError."
    except ValueError:
        pass


def test_abort_without_transaction_rejected(database):
    try:
        database.abort()
        assert False, "Expected ValueError."
    except ValueError:
        pass



def test_lpop(database):
    database.rpush("tasks", ["task1", "task2", "task3"])

    assert database.lpop("tasks") == "task1"
    assert database.lrange("tasks", 0, -1) == ["task2", "task3"]


def test_rpop(database):
    database.rpush("tasks", ["task1", "task2", "task3"])

    assert database.rpop("tasks") == "task3"
    assert database.lrange("tasks", 0, -1) == ["task1", "task2"]


def test_lpop_nonexistent_list(database):
    assert database.lpop("missing") is None


def test_rpop_nonexistent_list(database):
    assert database.rpop("missing") is None


def test_lpop_last_element(database):
    database.rpush("tasks", ["task1"])

    assert database.lpop("tasks") == "task1"
    assert database.lpop("tasks") is None


def test_rpop_last_element(database):
    database.rpush("tasks", ["task1"])

    assert database.rpop("tasks") == "task1"
    assert database.rpop("tasks") is None



def test_lpop_wrong_type(database):
    database.set("name", "Agraj")

    with pytest.raises(ValueError, match="WRONGTYPE"):
        database.lpop("name")


def test_rpop_wrong_type(database):
    database.set("name", "Agraj")

    with pytest.raises(ValueError, match="WRONGTYPE"):
        database.rpop("name")


def test_lpop_transaction_abort(database):
    database.rpush("tasks", ["task1", "task2"])

    database.begin()
    assert database.lpop("tasks") == "task1"

    database.abort()

    assert database.lrange("tasks", 0, -1) == ["task1", "task2"]


def test_rpop_transaction_abort(database):
    database.rpush("tasks", ["task1", "task2"])

    database.begin()
    assert database.rpop("tasks") == "task2"

    database.abort()

    assert database.lrange("tasks", 0, -1) == ["task1", "task2"]