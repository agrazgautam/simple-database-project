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
        

    def _set(self, arguments):
        """Execute SET key value."""

        if len(arguments) != 2:
            return "ERROR: Usage: SET <key> <value>"

        key, value = arguments

        self.engine.set(key, value)

        return "OK"


    def _get(self, arguments):
        """Execute GET key."""

        if len(arguments) != 1:
            return "ERROR: Usage: GET <key>"

        value = self.engine.get(arguments[0])

        if value is None:
            return "(nil)"

        return value


    def _delete(self, arguments):
        """Execute DEL key."""

        if len(arguments) != 1:
            return "ERROR: Usage: DEL <key>"

        deleted = self.engine.delete(arguments[0])

        return "1" if deleted else "0"


    def _exists(self, arguments):
        """Execute EXISTS key."""

        if len(arguments) != 1:
            return "ERROR: Usage: EXISTS <key>"

        exists = self.engine.exists(arguments[0])

        return "1" if exists else "0"


