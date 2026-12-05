"""
commands.py
"""
import shlex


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


        # arguments = command.split()[1:]
        arguments = shlex.split(command)[1:]

        # Transaction commands
        if operation == "BEGIN":
            return self._begin(arguments)

        elif operation == "COMMIT":
            return self._commit(arguments)

        elif operation == "ABORT":
            return self._abort(arguments)

        

        # MSET
        if operation == "MSET":
            return self._parse_mset(arguments)

        # MGET
        elif operation == "MGET":
            if len(arguments) < 1:
                return "ERROR: Usage: MGET <key1> [key2 ...]"

            return self._mget(arguments)
        

        # GET command
        elif operation == "GET":
            return self._get(arguments)
        

        elif operation == "DEL":
            return self._delete(arguments)
        

        elif operation == "EXISTS":
            return self._exists(arguments)
        

        elif operation == "RANGE":
            range_arguments = shlex.split(command)[1:]

            if len(range_arguments) != 2:
                return 'ERROR: Usage: RANGE "<start>" "<end>"'

            return self._range(range_arguments)
        
        
        elif operation == "EXIT":
            if arguments:
                return "ERROR: EXIT takes no arguments."

            return "EXIT"

        elif operation == "EXPIRE":
            return self._expire(arguments)
        

        elif operation == "TTL":
            return self._ttl(arguments)


        elif operation == "HSET":
            return self._hset(arguments)
        

        elif operation == "HGET":
            return self._hget(arguments)
        

        elif operation == "HGETALL":
            return self._hgetall(arguments)


        elif operation == "LPUSH":
            return self._lpush(arguments)

        elif operation == "RPUSH":
            return self._rpush(arguments)

        elif operation == "LPOP":
            return self._lpop(arguments)

        elif operation == "RPOP":
            return self._rpop(arguments)
        

        elif operation == "LRANGE":
            return self._lrange(arguments)


        elif operation == "INCR":
            return self._incr(arguments)

        elif operation == "DECR":
            return self._decr(arguments)


        elif operation == "FLUSHDB":
            return self._flushdb(arguments)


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
            # return "(nil)"
            return None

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



    def _parse_mset(self, arguments):
        """Validate and parse MSET arguments."""

        if len(arguments) < 2 or len(arguments) % 2 != 0:
            return (
                "ERROR: Usage: "
                "MSET <key1> <value1> [key2 value2 ...]"
            )

        pairs = []

        for i in range(0, len(arguments), 2):
            pairs.append((arguments[i], arguments[i + 1]))

        return self._mset(pairs)

    def _mset(self, pairs):
        """Execute MSET."""

        self.engine.mset(pairs)

        return "OK"

    def _mget(self, keys):
        """Execute MGET."""

        values = self.engine.mget(keys)

        results = []

        for value in values:
            results.append("nil" if value is None else value)

        return "\n".join(results)
    

    def _range(self, arguments):
        """Return keys within the specified range."""

        start, end = arguments

        keys = self.engine.range_keys(start, end)

        if not keys:
            # return "(nil)"
            return None

        return "\n".join(keys)


    def _expire(self, arguments):
        """Set expiration time for an existing key."""

        if len(arguments) != 2:
            return "ERROR: Usage: EXPIRE <key> <seconds>"

        key = arguments[0]

        try:
            seconds = int(arguments[1])
        except ValueError:
            return "ERROR: Expiration time must be a positive integer."
        

        if seconds <= 0:
            return "ERROR: Expiration time must be a positive integer."

        expired = self.engine.expire(key, seconds)

        return "1" if expired else "0"

    

    def _ttl(self, arguments):
        """Return the remaining lifetime of a key."""

        if len(arguments) != 1:
            return "ERROR: Usage: TTL <key>"

        return str(self.engine.ttl(arguments[0]))



    def _hset(self, arguments):
        """Create or update a hash field."""

        if len(arguments) != 3:
            raise ValueError("Usage: HSET key field value")

        key = arguments[0]
        field = arguments[1]
        value = arguments[2]

        result = self.engine.hset(key, field, value)

        return str(result)



    def _hget(self, arguments):
        """Retrieve a value from a hash field."""

        if len(arguments) != 2:
            raise ValueError("Usage: HGET key field")

        key = arguments[0]
        field = arguments[1]

        result = self.engine.hget(key, field)

        if result is None:
            # return "(nil)"
            return None

        return str(result)



    def _hgetall(self, arguments):
        """Retrieve all fields and values from a hash."""

        if len(arguments) != 1:
            raise ValueError("Usage: HGETALL key")

        key = arguments[0]
        results = self.engine.hgetall(key)

        if not results:
            # return "(nil)"
            return None

        output = []

        for field, value in results:
            output.append(str(field))
            output.append(str(value))

        return "\n".join(output)


    def _lpush(self, arguments):
        """Insert values at the beginning of a list."""

        if len(arguments) < 2:
            raise ValueError("Usage: LPUSH key value [value ...]")

        key = arguments[0]
        values = arguments[1:]

        result = self.engine.lpush(key, values)

        return str(result)


    def _rpush(self, arguments):
        """Insert values at the end of a list."""

        if len(arguments) < 2:
            raise ValueError("Usage: RPUSH key value [value ...]")

        key = arguments[0]
        values = arguments[1:]

        result = self.engine.rpush(key, values)

        return str(result)
    


    def _lrange(self, arguments):
        """Retrieve a range of elements from a list."""

        if len(arguments) != 3:
            raise ValueError("Usage: LRANGE key start stop")

        key = arguments[0]

        try:
            start = int(arguments[1])
            stop = int(arguments[2])
        except ValueError:
            raise ValueError("LRANGE indexes must be integers.")

        results = self.engine.lrange(key, start, stop)

        if not results:
            # return "(nil)"
            return None

        return "\n".join(str(value) for value in results)


    def _incr(self, arguments):
        """Increment a numeric value."""

        if len(arguments) != 1:
            return "ERROR: Usage: INCR <key>"

        result = self.engine.incr(arguments[0])

        return str(result)


    def _decr(self, arguments):
        """Decrement a numeric value."""

        if len(arguments) != 1:
            return "ERROR: Usage: DECR <key>"

        result = self.engine.decr(arguments[0])

        return str(result)



    def _flushdb(self, arguments):
        """Remove all keys from the database."""

        if len(arguments) != 0:
            return "ERROR: FLUSHDB does not accept arguments"

        return self.engine.flushdb()


    def _begin(self, arguments):
        """Start a transaction."""

        if arguments:
            return "ERROR: Usage: BEGIN"

        try:
            self.engine.begin()
        except ValueError as error:
            return f"ERROR: {error}"

        return "OK"


    def _commit(self, arguments):
        """Commit the active transaction."""

        if arguments:
            return "ERROR: Usage: COMMIT"

        try:
            self.engine.commit()
        except ValueError as error:
            return f"ERROR: {error}"

        return "OK"


    def _abort(self, arguments):
        """Abort the active transaction."""

        if arguments:
            return "ERROR: Usage: ABORT"

        try:
            self.engine.abort()
        except ValueError as error:
            return f"ERROR: {error}"

        return "OK"


    
    def _lpop(self, arguments):
        """Remove and return the first element of a list."""

        if len(arguments) != 1:
            return "ERROR: Usage: LPOP key"

        key = arguments[0]

        try:
            result = self.engine.lpop(key)
        except ValueError as error:
            return f"ERROR: {error}"

        if result is None:
            return None

        return result


    def _rpop(self, arguments):
        """Remove and return the last element of a list."""

        if len(arguments) != 1:
            return "ERROR: Usage: RPOP key"

        key = arguments[0]

        try:
            result = self.engine.rpop(key)
        except ValueError as error:
            return f"ERROR: {error}"

        if result is None:
            return None

        return result


