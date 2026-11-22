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



    def replay(self):
        """Read all valid records from the database file."""

        records = []
        valid_end = 0
        last_line_terminated = True

        with open(self.filename, "rb") as database_file:

            while True:
                line = database_file.readline()

                if not line:
                    break

                try:
                    record = json.loads(line.decode("utf-8"))

                    if not isinstance(record, list) or not record:
                        raise ValueError("Invalid record format.")

                    records.append(record)
                    valid_end = database_file.tell()
                    last_line_terminated = line.endswith(b"\n")

                except (
                    json.JSONDecodeError,
                    UnicodeDecodeError,
                    ValueError
                ) as error:

                    # Discard an incomplete final record.
                    if not line.endswith(b"\n"):
                        break

                    raise ValueError(
                        f"Corrupted database record near byte {valid_end}."
                    ) from error
                

        # Remove an incomplete final record.
        if os.path.getsize(self.filename) > valid_end:
            with open(self.filename, "r+b") as database_file:
                database_file.truncate(valid_end)
                database_file.flush()
                os.fsync(database_file.fileno())


        # Repair a valid final record without a newline.
        elif records and not last_line_terminated:
            with open(self.filename, "ab") as database_file:
                database_file.write(b"\n")
                database_file.flush()
                os.fsync(database_file.fileno())

        return records


    def close(self):
        """Flush and close the database file."""

        if not self.file.closed:
            self.file.flush()
            os.fsync(self.file.fileno())
            self.file.close()
