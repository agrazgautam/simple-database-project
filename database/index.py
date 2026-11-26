'''
index.py
'''


# DatabaseIndex class
class DatabaseIndex:
    """
    Custom in-memory index for the key-value database.

    Uses a list instead of Python dictionaries.
    """

    def __init__(self):
        '''Initialize'''
        self.entries = []


    def set(self, key, value):
        """Insert a new key or update an existing key."""

        for entry in self.entries:
            if entry[0] == key:
                entry[1] = value
                return

        self.entries.append([key, value])


    def get(self, key):
        """Retrieve a value by key. Return None if missing."""

        for entry in self.entries:
            if entry[0] == key:
                return entry[1]

        return None

    def delete(self, key):
        """Delete a key. Return True if deleted, otherwise False."""

        for entry in self.entries:
            if entry[0] == key:
                self.entries.remove(entry)
                return True

        return False

    def exists(self, key):
        """Check whether a key exists."""

        for entry in self.entries:
            if entry[0] == key:
                return True

        return False
    

    def items(self):
        """Return a copy of all key-value entries."""

        return [(entry[0], entry[1]) for entry in self.entries]

    

    def range_keys(self, start, end):
        """
        Return keys within an inclusive lexicographical range.

        An empty start or end represents an unbounded boundary.
        """

        matching_keys = []

        for entry in self.entries:
            key = entry[0]

            if start != "" and key < start:
                continue

            if end != "" and key > end:
                continue

            matching_keys.append(key)

        matching_keys.sort()

        return matching_keys
