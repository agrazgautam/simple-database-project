
"""test_commands.py"""
import pytest

from database.commands import CommandHandler
from database.engine import DatabaseEngine


@pytest.fixture
def handler(tmp_path):
    filename = tmp_path / "data.db"
    engine = DatabaseEngine(filename)

    yield CommandHandler(engine)

    engine.close()


def test_set_command(handler):
    assert handler.execute("SET name Agraj") == "OK"



def test_get_command(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("GET name") == "Agraj"


def test_get_missing_key(handler):
    # assert handler.execute("GET unknown") == "(nil)"
    assert handler.execute("GET unknown") is None


def test_update_command(handler):
    handler.execute("SET name Agraj")
    handler.execute("SET name Gautam")

    assert handler.execute("GET name") == "Gautam"


def test_delete_command(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("DEL name") == "1"
    # assert handler.execute("GET name") == "(nil)"
    assert handler.execute("GET name") is None


def test_delete_missing_key(handler):
    assert handler.execute("DEL unknown") == "0"



def test_exists_command(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("EXISTS name") == "1"
    assert handler.execute("EXISTS unknown") == "0"


def test_case_insensitive_commands(handler):
    assert handler.execute("set name Agraj") == "OK"
    assert handler.execute("get name") == "Agraj"


def test_set_value_with_spaces(handler):
    handler.execute("SET description Hello World From Python")

    assert handler.execute("GET description") == "Hello World From Python"



def test_empty_command(handler):
    assert handler.execute("") is None
    assert handler.execute("   ") is None



def test_invalid_set(handler):
    assert handler.execute("SET name") == "ERROR: Usage: SET <key> <value>"


def test_invalid_get(handler):
    assert handler.execute("GET") == "ERROR: Usage: GET <key>"


def test_invalid_delete(handler):
    assert handler.execute("DEL") == "ERROR: Usage: DEL <key>"


def test_invalid_exists(handler):
    assert handler.execute("EXISTS") == "ERROR: Usage: EXISTS <key>"



def test_unknown_command(handler):
    assert handler.execute("UNKNOWN something").startswith(
        "ERROR: Unknown command"
    )


def test_exit_command(handler):
    assert handler.execute("EXIT") == "EXIT"



def test_invalid_exit(handler):
    assert handler.execute("EXIT something") == "ERROR: EXIT takes no arguments."



def test_mset_command(handler):
    result = handler.execute(
        "MSET name Agraj city Denton age 22"
    )

    assert result == "OK"
    assert handler.execute("GET name") == "Agraj"
    assert handler.execute("GET city") == "Denton"
    assert handler.execute("GET age") == "22"


def test_mset_updates_existing_key(handler):
    handler.execute("SET name Old")
    handler.execute("MSET name Agraj city Denton")

    assert handler.execute("GET name") == "Agraj"


def test_mset_invalid_arguments(handler):
    result = handler.execute("MSET name Agraj city")

    assert result.startswith("ERROR:")


def test_mset_no_arguments(handler):
    result = handler.execute("MSET")

    assert result.startswith("ERROR:")


def test_mget_command(handler):
    handler.execute("MSET name Agraj city Denton")

    result = handler.execute("MGET name city")

    assert result == "Agraj\nDenton"


def test_mget_missing_key(handler):
    handler.execute("SET name Agraj")

    result = handler.execute("MGET name unknown")

    assert result == "Agraj\nnil"


def test_mget_preserves_order(handler):
    handler.execute("MSET first A second B third C")

    result = handler.execute("MGET third first second")

    assert result == "C\nA\nB"


def test_mget_no_arguments(handler):
    result = handler.execute("MGET")

    assert result.startswith("ERROR:")



def test_range_command(handler):
    handler.execute("SET apple red")
    handler.execute("SET banana yellow")
    handler.execute("SET cherry red")

    assert handler.execute("RANGE apple cherry") == (
        "apple\nbanana\ncherry\nEND"
    )



def test_range_open_start(handler):
    handler.execute("SET apple red")
    handler.execute("SET banana yellow")
    handler.execute("SET cherry red")

    assert handler.execute('RANGE "" banana') == "apple\nbanana\nEND"



def test_range_open_end(handler):
    handler.execute("SET apple red")
    handler.execute("SET banana yellow")
    handler.execute("SET cherry red")

    assert handler.execute('RANGE banana ""') == "banana\ncherry\nEND"


def test_range_no_matches(handler):
    handler.execute("SET apple red")
    handler.execute("SET banana yellow")

    # assert handler.execute("RANGE cat dog") == "(nil)"
    assert handler.execute("RANGE cat dog") == 'END'



def test_range_invalid_arguments(handler):
    assert handler.execute("RANGE apple") == (
        'ERROR: Usage: RANGE "<start>" "<end>"'
    )


def test_expire_existing_key(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("EXPIRE name 60") == "1"



def test_expire_missing_key(handler):
    assert handler.execute("EXPIRE missing 60") == "0"



def test_expire_invalid_duration(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("EXPIRE name abc") == (
        "ERROR: Expiration time must be a positive integer."
    )



def test_expire_zero_duration(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("EXPIRE name 0") == (
        "ERROR: Expiration time must be a positive integer."
    )


def test_expire_negative_duration(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("EXPIRE name -10") == (
        "ERROR: Expiration time must be a positive integer."
    )



def test_expire_invalid_arguments(handler):
    assert handler.execute("EXPIRE name") == (
        "ERROR: Usage: EXPIRE <key> <seconds>"
    )



def test_ttl_without_expiration(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("TTL name") == "-1"


def test_ttl_missing_key(handler):
    assert handler.execute("TTL missing") == "-2"


def test_ttl_with_expiration(handler):
    handler.execute("SET name Agraj")
    handler.execute("EXPIRE name 60")

    ttl = int(handler.execute("TTL name"))

    assert 0 <= ttl <= 60



def test_ttl_invalid_arguments(handler):
    assert handler.execute("TTL") == (
        "ERROR: Usage: TTL <key>"
    )


def test_hset_command(handler):
    assert handler.execute("HSET user:1 name Agraj") == "1"
    assert handler.execute("HSET user:1 city Denton") == "1"


def test_hset_update_command(handler):
    handler.execute("HSET user:1 name Agraj")

    assert handler.execute("HSET user:1 name Gautam") == "0"


def test_hget_command(handler):
    handler.execute("HSET user:1 name Agraj")

    assert handler.execute("HGET user:1 name") == "Agraj"


def test_hget_missing_field(handler):
    handler.execute("HSET user:1 name Agraj")

    # assert handler.execute("HGET user:1 age") == "(nil)"
    assert handler.execute("HGET user:1 age") is None


def test_hget_missing_hash(handler):
    assert handler.execute("HGET unknown name") is None


def test_hgetall_command(handler):
    handler.execute("HSET user:1 name Agraj")
    handler.execute("HSET user:1 city Denton")

    result = handler.execute("HGETALL user:1")

    assert result == "name\nAgraj\ncity\nDenton"


def test_hgetall_missing_hash(handler):
    assert handler.execute("HGETALL unknown") is None


def test_hset_invalid_arguments(handler):
    with pytest.raises(ValueError):
        handler.execute("HSET user:1 name")


def test_hget_invalid_arguments(handler):
    with pytest.raises(ValueError):
        handler.execute("HGET user:1")


def test_hgetall_invalid_arguments(handler):
    with pytest.raises(ValueError):
        handler.execute("HGETALL")




def test_lpush_command(handler):
    assert handler.execute("LPUSH colors red blue") == "2"

    assert handler.execute("LRANGE colors 0 -1") == "blue\nred"


def test_rpush_command(handler):
    assert handler.execute("RPUSH colors red blue") == "2"

    assert handler.execute("LRANGE colors 0 -1") == "red\nblue"


def test_lpush_existing_list(handler):
    handler.execute("RPUSH colors red blue")

    assert handler.execute("LPUSH colors green") == "3"

    assert handler.execute("LRANGE colors 0 -1") == (
        "green\nred\nblue"
    )


def test_rpush_existing_list(handler):
    handler.execute("RPUSH colors red blue")

    assert handler.execute("RPUSH colors green") == "3"

    assert handler.execute("LRANGE colors 0 -1") == (
        "red\nblue\ngreen"
    )


def test_lrange_specific_range(handler):
    handler.execute("RPUSH numbers one two three four")

    assert handler.execute("LRANGE numbers 1 2") == (
        "two\nthree"
    )


def test_lrange_negative_indexes(handler):
    handler.execute("RPUSH numbers one two three four")

    assert handler.execute("LRANGE numbers -2 -1") == (
        "three\nfour"
    )


def test_lrange_empty_list(handler):
    assert handler.execute("LRANGE unknown 0 -1") is None


def test_lpush_quoted_values(handler):
    handler.execute('LPUSH messages "Hello there" "How are you?"')

    assert handler.execute("LRANGE messages 0 -1") == (
        "How are you?\nHello there"
    )


def test_lpush_invalid_arguments(handler):
    with pytest.raises(ValueError):
        handler.execute("LPUSH colors")


def test_rpush_invalid_arguments(handler):
    with pytest.raises(ValueError):
        handler.execute("RPUSH colors")


def test_lrange_invalid_arguments(handler):
    with pytest.raises(ValueError):
        handler.execute("LRANGE colors 0")


def test_lrange_invalid_indexes(handler):
    with pytest.raises(ValueError):
        handler.execute("LRANGE colors abc xyz")



def test_incr_command(handler):
    assert handler.execute("INCR counter") == "1"
    assert handler.execute("INCR counter") == "2"


def test_decr_command(handler):
    assert handler.execute("DECR counter") == "-1"
    assert handler.execute("DECR counter") == "-2"


def test_incr_existing_value(handler):
    handler.execute("SET counter 10")

    assert handler.execute("INCR counter") == "11"


def test_decr_existing_value(handler):
    handler.execute("SET counter 10")

    assert handler.execute("DECR counter") == "9"


def test_incr_invalid_arguments(handler):
    assert handler.execute("INCR") == "ERROR: Usage: INCR <key>"


def test_decr_invalid_arguments(handler):
    assert handler.execute("DECR") == "ERROR: Usage: DECR <key>"



def test_flushdb_command(handler):
    handler.execute("SET name Agraj")
    handler.execute("SET age 22")

    assert handler.execute("FLUSHDB") == "OK"

    # assert handler.execute("GET name") == "(nil)"
    assert handler.execute("GET name") is None
    assert handler.execute("GET age") is None


def test_flushdb_invalid_arguments(handler):
    assert (
        handler.execute("FLUSHDB extra")
        == "ERROR: FLUSHDB does not accept arguments"
    )


def test_flushdb_allows_new_operations(handler):
    handler.execute("FLUSHDB")

    assert handler.execute("SET name Agraj") == "OK"
    assert handler.execute("GET name") == "Agraj"


def test_begin_command(handler):
    assert handler.execute("BEGIN") == "OK"
    assert handler.engine.transaction_active is True

    handler.execute("ABORT")


def test_commit_command(handler):
    assert handler.execute("BEGIN") == "OK"
    assert handler.execute("SET name Agraj") == "OK"

    assert handler.execute("MSET city Denton age 22") == "OK"

    assert handler.execute("HSET user:1 name Agraj") == "1"
    assert handler.execute("HSET user:1 city Denton") == "1"

    assert handler.execute("COMMIT") == "OK"

    assert handler.execute("GET name") == "Agraj"
    assert handler.execute("GET city") == "Denton"
    assert handler.execute("GET age") == "22"
    assert handler.execute("HGET user:1 name") == "Agraj"
    assert handler.execute("HGET user:1 city") == "Denton"

    assert handler.engine.transaction_active is False


def test_abort_command(handler):
    handler.execute("SET name Agraj")

    handler.execute("BEGIN")
    handler.execute("SET name Changed")

    assert handler.execute("ABORT") == "OK"
    assert handler.execute("GET name") == "Agraj"


def test_nested_begin_command(handler):
    handler.execute("BEGIN")

    result = handler.execute("BEGIN")

    assert result.startswith("ERROR:")

    handler.execute("ABORT")

def test_commit_without_begin_command(handler):
    result = handler.execute("COMMIT")

    assert result.startswith("ERROR:")



def test_abort_without_begin_command(handler):
    result = handler.execute("ABORT")

    assert result.startswith("ERROR:")


def test_transaction_commands_reject_arguments(handler):
    assert handler.execute("BEGIN extra") == "ERROR: Usage: BEGIN"
    assert handler.execute("COMMIT extra") == "ERROR: Usage: COMMIT"
    assert handler.execute("ABORT extra") == "ERROR: Usage: ABORT"



def test_lpop_command(handler):
    handler.execute("RPUSH tasks task1 task2 task3")

    assert handler.execute("LPOP tasks") == "task1"
    assert handler.execute("LRANGE tasks 0 -1") == ("task2\ntask3")


def test_rpop_command(handler):
    handler.execute("RPUSH tasks task1 task2 task3")

    assert handler.execute("RPOP tasks") == "task3"
    assert handler.execute("LRANGE tasks 0 -1") == ("task1\ntask2")


def test_lpop_missing_list(handler):
    assert handler.execute("LPOP missing") is None


def test_rpop_missing_list(handler):
    assert handler.execute("RPOP missing") is None


def test_lpop_invalid_arguments(handler):
    assert (
        handler.execute("LPOP")
        == "ERROR: Usage: LPOP key"
    )


def test_rpop_invalid_arguments(handler):
    assert (
        handler.execute("RPOP")
        == "ERROR: Usage: RPOP key"
    )


def test_lpop_wrong_type(handler):
    handler.execute("SET name Agraj")

    assert (
        handler.execute("LPOP name")
        == "ERROR: WRONGTYPE: Key is not a list."
    )


def test_rpop_wrong_type(handler):
    handler.execute("SET name Agraj")

    assert (
        handler.execute("RPOP name")
        == "ERROR: WRONGTYPE: Key is not a list."
    )