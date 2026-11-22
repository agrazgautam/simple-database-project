'''
storage.py
'''


import json
import os
import threading



import json
import os
import threading


class Storage:
    """
    Append-only persistent storage for the key-value database.

    Records are stored as JSON arrays, one record per line.
    """

    def __init__(self, filename="data.db"):
        self.filename = filename
        self.lock = threading.Lock()

        # Create the database file if it does not exist.
        self.file = open(self.filename, "ab")


    def append(self, record):
        """Append one record and synchronize it to disk."""

        self.append_batch([record])


    def append_batch(self, records):
        """Append multiple records in one write operation."""


        if not records:
            return

        serialized_records = []


        for record in records:
            if not isinstance(record, list) or not record:
                raise ValueError(
                    "Each record must be a non-empty list."
                )

            serialized = json.dumps(record, ensure_ascii=False)
            serialized_records.append(
                serialized.encode("utf-8") + b"\n"
            )

        data = b"".join(serialized_records)

        with self.lock:
            self.file.write(data)
            self.file.flush()
            os.fsync(self.file.fileno())



    
