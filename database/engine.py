"""
engine.py
"""

import copy
import time

from database.index import DatabaseIndex
from database.storage import Storage


# database Engine class
class DatabaseEngine:
    """
    Main database engine.

    Coordinates the in-memory index and persistent storage.
    """

    def __init__(self, filename="data.db"):
        self.index = DatabaseIndex()
        self.storage = Storage(filename)

        self.transaction_active = False
        self.transaction_records = []
        self.original_index = None

        # Recover the database state from the operation log.
        self._recover()



    def _persist(self, record):
        """Persist a record or buffer it during a transaction."""

        if self.transaction_active:
            self.transaction_records.append(record)
        else:
            self.storage.append(record)


    def _persist_batch(self, records):
        """Persist multiple records or buffer them during a transaction."""

        if self.transaction_active:
            self.transaction_records.extend(records)
        else:
            self.storage.append_batch(records)



    def _recover(self):
        """Rebuild the index by replaying stored records."""

        records = self.storage.replay()

        for record in records:
            self._apply_record(record)



    def _apply_record(self, record):
        """Apply a stored operation to the in-memory index."""

        if not isinstance(record, list) or not record:
            raise ValueError("Invalid database record.")

        operation = record[0]

        if operation == "SET":
            if len(record) != 3:
                raise ValueError("Invalid SET record.")

            self.index.set(record[1], record[2])

        elif operation == "DEL":
            if len(record) != 2:
                raise ValueError("Invalid DEL record.")

            self.index.delete(record[1])


        elif operation == "EXPIRE":
            if len(record) != 3:
                raise ValueError("Invalid EXPIRE record.")

            key = record[1]
            expiration_timestamp = record[2]

            if (
                isinstance(expiration_timestamp, bool)
                or not isinstance(expiration_timestamp, (int, float))
            ):
                raise ValueError("Invalid expiration timestamp.")

            self.index.restore_expiration(key, expiration_timestamp)


        elif operation == "HSET":
            if len(record) != 4:
                raise ValueError("Invalid HSET record.")

            key = record[1]
            field = record[2]
            value = record[3]

            self.index.hset(key, field, value)


        elif operation == "LPUSH":
            if len(record) != 3:
                raise ValueError("Invalid LPUSH record.")

            key = record[1]
            values = record[2]

            self.index.lpush(key, values)


        elif operation == "RPUSH":
            if len(record) != 3:
                raise ValueError("Invalid RPUSH record.")

            key = record[1]
            values = record[2]

            self.index.rpush(key, values)


        elif operation == "LPOP":
            if len(record) != 2:
                raise ValueError("Invalid LPOP record.")

            self.index.lpop(record[1])

        elif operation == "RPOP":
            if len(record) != 2:
                raise ValueError("Invalid RPOP record.")

            self.index.rpop(record[1])


        
        elif operation == "INCR":
            if len(record) != 2:
                raise ValueError("Invalid INCR record.")

            self.index.incr(record[1])


        elif operation == "DECR":
            if len(record) != 2:
                raise ValueError("Invalid DECR record.")

            self.index.decr(record[1])


        elif operation == "FLUSHDB":
            if len(record) != 1:
                raise ValueError("Invalid FLUSHDB record.")

            self.index.clear()


        else:
            raise ValueError(
                f"Unknown database operation: {operation}"
            )

        

    def set(self, key, value):
        """Store or update a key-value pair."""

        record = ["SET", key, value]

        # Persist first.
        # self.storage.append(record)
        self._persist(record)

        # Update the in-memory index.
        self.index.set(key, value)

    def get(self, key):
        """Retrieve a value from the database."""

        return self.index.get(key)
    

    def delete(self, key):
        """Delete a key from the database."""

        if not self.index.exists(key):
            return False

        record = ["DEL", key]

        # Persist deletion first.
        # self.storage.append(record)
        self._persist(record)

        # Update the in-memory index.
        self.index.delete(key)

        return True
    

    def exists(self, key):
        """Check whether a key exists."""

        return self.index.exists(key)

    def mset(self, pairs):
        """Store multiple key-value pairs."""

        pairs = list(pairs)

        if not pairs:
            raise ValueError("MSET requires at least one pair.")

        records = []

        for key, value in pairs:
            records.append(["SET", key, value])

        # self.storage.append_batch(records)
        self._persist_batch(records)

        for key, value in pairs:
            self.index.set(key, value)

    def mget(self, keys):
        """Retrieve multiple values in the requested order."""

        results = []

        for key in keys:
            results.append(self.index.get(key))

        return results


    def range_keys(self, start, end):
        """Return keys within an inclusive lexicographical range."""
        return self.index.range_keys(start, end)


    def expire(self, key, seconds):
        """Set the expiration time for an existing key."""

        if not self.index.exists(key):
            return False

        expiration_timestamp = time.time() + seconds

        record = ["EXPIRE", key, expiration_timestamp]

        # Persist expiration first.
        
        self._persist(record)

        # Update the in-memory index.
        return self.index.set_expiration(
            key,
            expiration_timestamp
        )


    def ttl(self, key):
        """Return the remaining lifetime of a key."""

        return self.index.ttl(key)



    def hset(self, key, field, value):
        """Create or update a hash field."""

        if self.index.exists(key):
            is_hash = False

            for hash_entry in self.index.hashes:
                if hash_entry[0] == key:
                    is_hash = True
                    break

            if not is_hash:
                raise ValueError("WRONGTYPE: Key is not a hash.")

        record = ["HSET", key, field, value]

        # Persist the operation first.
        # self.storage.append(record)
        self._persist(record)

        # Update the in-memory index.
        return self.index.hset(key, field, value)



    def hget(self, key, field):
        """Retrieve a field from a hash."""

        return self.index.hget(key, field)


    def hgetall(self, key):
        """Retrieve all fields and values from a hash."""

        return self.index.hgetall(key)



    def lpush(self, key, values):
        """Insert values at the beginning of a list and persist the operation."""

        values = list(values)

        if not values:
            raise ValueError("LPUSH requires at least one value.")

        if self.index.exists(key):
            is_list = False

            for list_entry in self.index.lists:
                if list_entry[0] == key:
                    is_list = True
                    break

            if not is_list:
                raise ValueError("WRONGTYPE: Key is not a list.")

        record = ["LPUSH", key, values]

        
        self._persist(record)

        return self.index.lpush(key, values)
        


    def rpush(self, key, values):
        """Insert values at the end of a list and persist the operation."""

        values = list(values)

        if not values:
            raise ValueError("RPUSH requires at least one value.")

        if self.index.exists(key):
            is_list = False

            for list_entry in self.index.lists:
                if list_entry[0] == key:
                    is_list = True
                    break

            if not is_list:
                raise ValueError("WRONGTYPE: Key is not a list.")

        record = ["RPUSH", key, values]

        
        self._persist(record)

        return self.index.rpush(key, values)



    def lrange(self, key, start, stop):
        """Retrieve a range of elements from a list."""

        return self.index.lrange(key, start, stop)


    def incr(self, key):
        """Increment a numeric value and persist the result."""

        new_value = self.index.incr(key)

        # self.storage.append(["INCR", key])
        self._persist(["INCR", key])

        return new_value



    def decr(self, key):
        """Decrement a numeric value and persist the result."""

        new_value = self.index.decr(key)

        # self.storage.append(["DECR", key])
        self._persist(["DECR", key])

        return new_value



    def flushdb(self):
        """Remove all database data and persist the operation."""

        # self.storage.append(["FLUSHDB"])
        self._persist(["FLUSHDB"])

        self.index.clear()

        return "OK"


    def begin(self):
        """Start a transaction."""

        if self.transaction_active:
            raise ValueError("A transaction is already active.")

        self.original_index = self.index
        self.index = copy.deepcopy(self.index)

        self.transaction_records = []
        self.transaction_active = True

        return True


    def commit(self):
        """Persist all buffered operations and finish the transaction."""

        if not self.transaction_active:
            raise ValueError("No active transaction.")

        if self.transaction_records:
            self.storage.append_batch(self.transaction_records)

        self.original_index = None
        self.transaction_records = []
        self.transaction_active = False

        return True


    def abort(self):
        """Discard buffered operations and restore the original index."""

        if not self.transaction_active:
            raise ValueError("No active transaction.")

        self.index = self.original_index

        self.original_index = None
        self.transaction_records = []
        self.transaction_active = False

        return True


    
    
    def lpop(self, key):
        """Remove and return the first element of a list."""

        if not self.index.exists(key):
            return None

        list_entry = None

        for entry in self.index.lists:
            if entry[0] == key:
                list_entry = entry
                break

        if list_entry is None:
            raise ValueError("WRONGTYPE: Key is not a list.")

        if not list_entry[1]:
            return None

        self._persist(["LPOP", key])

        return self.index.lpop(key)


    def rpop(self, key):
        """Remove and return the last element of a list."""

        if not self.index.exists(key):
            return None

        list_entry = None

        for entry in self.index.lists:
            if entry[0] == key:
                list_entry = entry
                break

        if list_entry is None:
            raise ValueError("WRONGTYPE: Key is not a list.")

        if not list_entry[1]:
            return None

        self._persist(["RPOP", key])

        return self.index.rpop(key)




    def close(self):
        """Close the database and its persistent storage."""

        self.storage.close()



