"""cli.py"""


class CLI:
    """
    Command-line interface for the key-value database.
    """

    def __init__(self, command_handler):
        self.command_handler = command_handler

    def run(self):
        """Read and execute commands until EXIT or EOF."""

        while True:
            try:
                command = input()

            except EOFError:
                break

            result = self.command_handler.execute(command)

            if result == "EXIT":
                break

            if result is not None:
                print(result)
