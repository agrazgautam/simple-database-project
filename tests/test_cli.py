
"""test_cli.py"""

from database.cli import CLI


class MockCommandHandler:
    """Simple command handler for CLI testing."""

    def __init__(self):
        self.commands = []

    def execute(self, command):
        self.commands.append(command)

        if command == "EXIT":
            return "EXIT"

        if command == "SET name Agraj":
            return "OK"

        if command == "GET name":
            return "Agraj"

        return None


def test_cli_execution(monkeypatch, capsys):
    handler = MockCommandHandler()
    cli = CLI(handler)

    commands = iter([
        "SET name Agraj",
        "GET name",
        "EXIT"
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda: next(commands)
    )

    cli.run()

    captured = capsys.readouterr()

    assert captured.out == "OK\nAgraj\n"
    assert handler.commands == [
        "SET name Agraj",
        "GET name",
        "EXIT"
    ]


def test_cli_handles_eof(monkeypatch, capsys):
    handler = MockCommandHandler()
    cli = CLI(handler)

    def raise_eof():
        raise EOFError

    monkeypatch.setattr("builtins.input", raise_eof)

    cli.run()

    captured = capsys.readouterr()

    assert captured.out == ""
    assert handler.commands == []




def test_cli_ignores_empty_command(monkeypatch, capsys):
    handler = MockCommandHandler()
    cli = CLI(handler)

    commands = iter([
        "",
        "EXIT"
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda: next(commands)
    )

    cli.run()

    captured = capsys.readouterr()

    assert captured.out == ""
