"""
commands.py
"""


# command handler to parse commads
class CommandHandler:
    """
    Parses commands and executes database operations.
    """

    def __init__(self, engine):
        self.engine = engine


    def execute(self, command):
        """Parse and execute a command."""

        command = command.strip()

        if not command:
            return None

        # Preserve spaces inside SET values.
        parts = command.split(maxsplit=2)

        operation = parts[0].upper()

        if operation == "SET":
            if len(parts) != 3:
                return "ERROR: Usage: SET <key> <value>"

            return self._set([parts[1], parts[2]])

        arguments = command.split()[1:]

        # GET command
        if operation == "GET":
            return self._get(arguments)
        

        elif operation == "DEL":
            return self._delete(arguments)
        

        elif operation == "EXISTS":
            return self._exists(arguments)
        

        elif operation == "EXIT":
            if arguments:
                return "ERROR: EXIT takes no arguments."

            return "EXIT"

        else:
            return f"ERROR: Unknown command '{operation}'."
        

    


