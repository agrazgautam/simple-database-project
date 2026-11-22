'''
storage.py
'''


import json
import os
import threading


class Storage:
    """
    Append-only persistent storage for the key-value database.
    """

    def __init__(self, filename="data.db"):
        self.filename = filename
        self.lock = threading.Lock()

        # Create the database file if it does not exist.
        self.file = open(self.filename, "ab")