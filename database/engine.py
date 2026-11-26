"""
engine.py
"""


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

        # Recover the database state from the operation log.
        self._recover()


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

        else:
            raise ValueError(
                f"Unknown database operation: {operation}"
            )
        

    def set(self, key, value):
        """Store or update a key-value pair."""

        record = ["SET", key, value]

        # Persist first.
        self.storage.append(record)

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
        self.storage.append(record)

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

        self.storage.append_batch(records)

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

    
    def close(self):
        """Close the database and its persistent storage."""

        self.storage.close()


