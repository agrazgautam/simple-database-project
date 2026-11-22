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

            key = record[1]
            value = record[2]

            self.index.set(key, value)

        elif operation == "DEL":
            if len(record) != 2:
                raise ValueError("Invalid DEL record.")

            key = record[1]

            self.index.delete(key)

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

    

    def close(self):
        """Close the database and its persistent storage."""

        self.storage.close()


