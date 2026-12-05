'''
index.py
'''
import time


# DatabaseIndex class
class DatabaseIndex:
    """
    Custom in-memory index for the key-value database.

    Uses a list instead of Python dictionaries.
    """

    def __init__(self):
        '''Initialize'''
        # add entries
        self.entries = []

        # add expirations
        self.expirations = []

        # add methods for hashes
        self.hashes = []

        # add list storage
        self.lists = []


    def clear(self):
        """Remove all keys and associated data from the index."""

        self.entries.clear()
        self.expirations.clear()
        self.hashes.clear()
        self.lists.clear()



    def _clear_expiration(self, key):
        """Remove expiration metadata for a key."""

        for expiration in self.expirations:
            if expiration[0] == key:
                self.expirations.remove(expiration)
                return


    def _clear_hash(self, key):
        """Remove hash data associated with a key."""

        for hash_entry in self.hashes:
            if hash_entry[0] == key:
                self.hashes.remove(hash_entry)
                return


    def _clear_list(self, key):
        """Remove list data associated with a key."""

        for entry in self.lists:
            if entry[0] == key:
                self.lists.remove(entry)
                return


    def _remove_if_expired(self, key):
        """Remove a key if its expiration timestamp has passed."""
        for expiration in self.expirations:
            if expiration[0] == key:
                if expiration[1] <= time.time():
                    # Remove both expiration and entry
                    self.expirations.remove(expiration)
                    self._delete_expired(key)
                    return True

        return False


    def _delete_expired(self, key):
        """Delete method for removing expired keys"""

        for entry in self.entries:
            if entry[0] == key:
                self.entries.remove(entry)
                break

        self._clear_hash(key)
        self._clear_list(key)

  


    def _purge_expired(self):
        """Remove all expired keys."""
        for expiration in self.expirations[:]:
            if expiration[1] <= time.time():
                self.delete(expiration[0])


    def set(self, key, value):
        """Insert a new key or update an existing key."""

        # Remove all expired keys
        self._purge_expired()

        # overwrite exxpiration
        self._clear_expiration(key)

        # overwrite a hash key
        self._clear_hash(key)

        # overwrite a list key
        self._clear_list(key)

        for entry in self.entries:
            if entry[0] == key:
                entry[1] = value
                return

        self.entries.append([key, value])


    def get(self, key):
        """Retrieve a value by key. Return None if missing."""

        # remove the key if it is expired
        self._remove_if_expired(key)

        for entry in self.entries:
            if entry[0] == key:
                return entry[1]

        return None

    def delete(self, key):
        """Delete a key. Return True if deleted, otherwise False."""

        self._remove_if_expired(key)

        for entry in self.entries:
            if entry[0] == key:
                self.entries.remove(entry)
                self._clear_expiration(key)
                self._clear_hash(key)
                self._clear_list(key)
                return True



        self._clear_expiration(key)
        self._clear_hash(key)
        self._clear_list(key)

        return False

    def exists(self, key):
        """Check whether a key exists."""

        self._remove_if_expired(key)

        for entry in self.entries:
            if entry[0] == key:
                return True

        return False
    

    def items(self):
        """Return a copy of all key-value entries."""

        self._purge_expired()

        return [(entry[0], entry[1]) for entry in self.entries]

    

    def range_keys(self, start, end):
        """
        Return keys within an inclusive lexicographical range.

        An empty start or end represents an unbounded boundary.
        """

        self._purge_expired()

        matching_keys = []

        for entry in self.entries:
            key = entry[0]

            if start != "" and key < start:
                continue

            if end != "" and key > end:
                continue

            matching_keys.append(key)

        matching_keys.sort()
        matching_keys.append('END')

        return matching_keys


    def set_expiration(self, key, expiration_timestamp):
        """Set an absolute expiration timestamp for an existing key."""
        self._remove_if_expired(key)

        if not self.exists(key):
            return False

        for expiration in self.expirations:
            if expiration[0] == key:
                expiration[1] = expiration_timestamp
                return True

        self.expirations.append([key, expiration_timestamp])
        return True


    def restore_expiration(self, key, expiration_timestamp):
        """Restore expiration metadata during database recovery."""

        if not self.exists_without_expiration_check(key):
            return False

        for expiration in self.expirations:
            if expiration[0] == key:
                expiration[1] = expiration_timestamp
                return True

        self.expirations.append([key, expiration_timestamp])
        return True


    def exists_without_expiration_check(self, key):
        """Check whether a key exists without triggering expiration."""

        for entry in self.entries:
            if entry[0] == key:
                return True

        return False
    

    def ttl(self, key):
        """
        Return remaining lifetime in seconds.

        -2: Key does not exist or has expired.
        -1: Key exists without an expiration.
        >= 0: Remaining lifetime in seconds.
        """
        self._remove_if_expired(key)

        if not self.exists(key):
            return -2

        for expiration in self.expirations:

            if expiration[0] == key:
                remaining = expiration[1] - time.time()

                if remaining <= 0:
                    self.delete(key)
                    return -2

                return int(remaining)

        return -1


    def hset(self, key, field, value):
        """
        Set a field in a hash.

        Returns 1 if the field is new, or 0 if it is updated.
        """

        self._purge_expired()

        hash_entry = None

        for entry in self.hashes:
            if entry[0] == key:
                hash_entry = entry
                break


        # Create a new hash if the key does not exist.
        if hash_entry is None:
            if self.exists_without_expiration_check(key):
                raise ValueError("WRONGTYPE: Key is not a hash.")

            self.entries.append([key, None])
            hash_entry = [key, []]
            self.hashes.append(hash_entry)


        # Update an existing field.
        for field_entry in hash_entry[1]:
            if field_entry[0] == field:
                field_entry[1] = value
                return 0


        # Insert a new field.
        hash_entry[1].append([field, value])
        return 1
    

    def hget(self, key, field):
        """Retrieve one field from a hash."""

        self._remove_if_expired(key)

        for hash_entry in self.hashes:
            if hash_entry[0] == key:
                for field_entry in hash_entry[1]:
                    if field_entry[0] == field:
                        return field_entry[1]

        return None
    

    def hgetall(self, key):
        """Return all field-value pairs in a hash."""

        self._remove_if_expired(key)

        for hash_entry in self.hashes:
            if hash_entry[0] == key:
                return [
                    [field_entry[0], field_entry[1]]
                    for field_entry in hash_entry[1]
                ]

        return []



    def lpush(self, key, values):
        """Insert one or more values at the beginning of a list."""

        self._purge_expired()

        list_entry = None

        for entry in self.lists:
            if entry[0] == key:
                list_entry = entry
                break

        if list_entry is None:
            if self.exists_without_expiration_check(key):
                raise ValueError("WRONGTYPE: Key is not a list.")

            self.entries.append([key, None])
            list_entry = [key, []]
            self.lists.append(list_entry)

        for value in values:
            list_entry[1].insert(0, value)

        return len(list_entry[1])




    def rpush(self, key, values):
        """Insert one or more values at the end of a list."""

        self._purge_expired()

        list_entry = None

        for entry in self.lists:
            if entry[0] == key:
                list_entry = entry
                break

        if list_entry is None:
            if self.exists_without_expiration_check(key):
                raise ValueError("WRONGTYPE: Key is not a list.")

            self.entries.append([key, None])
            list_entry = [key, []]
            self.lists.append(list_entry)

        for value in values:
            list_entry[1].append(value)

        return len(list_entry[1])


    
    def lpop(self, key):
        """Remove and return the first element of a list."""

        self._remove_if_expired(key)

        for entry in self.lists:
            if entry[0] == key:
                value = entry[1].pop(0)

                

                return value

        return None


    def rpop(self, key):
        """Remove and return the last element of a list."""

        self._remove_if_expired(key)

        for entry in self.lists:
            if entry[0] == key:
                value = entry[1].pop()

                

                return value

        return None




    def lrange(self, key, start, stop):
        """Return a range of list elements using inclusive indexes."""

        self._remove_if_expired(key)

        list_entry = None

        for entry in self.lists:
            if entry[0] == key:
                list_entry = entry
                break

        if list_entry is None:
            if self.exists_without_expiration_check(key):
                raise ValueError("WRONGTYPE: Key is not a list.")

            return []

        values = list_entry[1]
        length = len(values)

        # Support negative indexes.
        if start < 0:
            start = length + start

        if stop < 0:
            stop = length + stop


        # Keep indexes within valid bounds.
        start = max(start, 0)
        stop = min(stop, length - 1)

        if start > stop or start >= length:
            return []

        return values[start:stop + 1]
        


    def incr(self, key):
        """Increment a numeric value by one."""

        self._purge_expired()

        current_value = self.get(key)
        current_hash_value = []
        current_list_value = []

        if current_value is None:
            current_hash_value = self.hgetall(key)
            try:
                current_list_value = self.lrange(key, 0, -1)
            except Exception:
                current_list_value = []


        if current_list_value != []:
            raise ValueError("Value is a list")

        if current_hash_value != []:
            raise ValueError("Value is a hash")
        

        if current_value is None:
            if self.exists_without_expiration_check(key):
                raise ValueError("WRONGTYPE: Key is not a string.")

            new_value = 1
            self.entries.append([key, str(new_value)])

            return new_value
        

        try:
            numeric_value = int(current_value)
        except (ValueError, TypeError):
            raise ValueError("Value is not an integer.")

        new_value = numeric_value + 1

        # Update the existing entry directly.
        # Do not call set(), because set() clears expiration metadata.
        for entry in self.entries:
            if entry[0] == key:
                entry[1] = str(new_value)
                return new_value

        return new_value




    def decr(self, key):
        """Decrement a numeric value by one."""

        self._purge_expired()

        current_value = self.get(key)
        current_hash_value = []
        current_list_value = []

        if current_value is None:
            current_hash_value = self.hgetall(key)
            try:
                current_list_value = self.lrange(key, 0, -1)
            except Exception:
                current_list_value = []


        if current_list_value != []:
            raise ValueError("Value is a list")

        if current_hash_value != []:
            raise ValueError("Value is a hash")

        if current_value is None:
            if self.exists_without_expiration_check(key):
                raise ValueError("WRONGTYPE: Key is not a string.")

            new_value = -1
            self.entries.append([key, str(new_value)])

            return new_value

        try:
            numeric_value = int(current_value)
        except (ValueError, TypeError):
            raise ValueError("Value is not an integer.")

        new_value = numeric_value - 1

        # Update the existing entry directly.
        for entry in self.entries:
            if entry[0] == key:
                entry[1] = str(new_value)
                return new_value

        return new_value