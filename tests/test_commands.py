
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
    assert handler.execute("GET unknown") == "(nil)"


def test_update_command(handler):
    handler.execute("SET name Agraj")
    handler.execute("SET name Gautam")

    assert handler.execute("GET name") == "Gautam"


def test_delete_command(handler):
    handler.execute("SET name Agraj")

    assert handler.execute("DEL name") == "1"
    assert handler.execute("GET name") == "(nil)"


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
