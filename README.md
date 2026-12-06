# Build a Database: The Simple Key-Value Store

A lightweight, persistent key-value database implemented in Python. This project explores the fundamental concepts behind database systems, including in-memory indexing, append-only storage, data recovery, list and hash data structures, expiration, and transaction management.

The database provides a command-line interface (CLI) for interacting with stored data and uses an append-only operation log to maintain persistence across application restarts.

## Features

- **Key-Value Operations:** Store, retrieve, delete, and check the existence of key-value pairs.
- **Batch Operations:** Set and retrieve multiple keys using `MSET` and `MGET`.
- **Range Queries:** Retrieve keys within an inclusive lexicographical range.
- **Key Expiration:** Set expiration times and check the remaining time-to-live (TTL) of keys.
- **Hash Data Structures:** Store and retrieve multiple field-value pairs under a single key.
- **List Data Structures:** Support insertion, retrieval, and removal of elements from both ends of a list.
- **Numeric Operations:** Increment and decrement numeric values.
- **Transactions:** Group multiple operations using `BEGIN`, `COMMIT`, and `ABORT`.
- **Persistent Storage:** Maintain database state through an append-only JSON Lines operation log.
- **Automatic Recovery:** Reconstruct the in-memory database by replaying stored operations when the database starts.
- **Database Reset:** Remove all stored data using `FLUSHDB`.
- **Automated Testing:** Comprehensive test suite using pytest.
- **Continuous Integration:** GitHub Actions workflow for automated testing and code-quality checks.

## Project Structure

```text
simple-database-project/
│
├── database/
│   ├── __init__.py
│   ├── cli.py
│   ├── commands.py
│   ├── engine.py
│   ├── index.py
│   └── storage.py
│
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_commands.py
│   ├── test_engine.py
│   ├── test_index.py
│   └── test_storage.py
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── main.py
├── requirements.txt
├── pyproject.toml
├── README.md
└── .gitignore
```

### Main Components

| Component | Responsibility |
|---|---|
| `main.py` | Application entry point. |
| `database/cli.py` | Runs the interactive command-line interface. |
| `database/commands.py` | Parses and executes user commands. |
| `database/engine.py` | Coordinates database operations, persistence, recovery, and transactions. |
| `database/index.py` | Maintains the in-memory database index and data structures. |
| `database/storage.py` | Handles append-only storage, record serialization, and replay. |
| `tests/` | Contains automated tests for the database components. |
| `.github/workflows/tests.yml` | Defines the GitHub Actions CI workflow. |
| `pyproject.toml` | Contains project tooling and Ruff configuration. |
| `requirements.txt` | Lists project dependencies. |

## Requirements

- Python 3.10 or later (Python 3.14 is used for development and CI).
- pip
- Git (optional, for cloning the repository)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/agrazgautam/simple-database-project.git
cd simple-database-project
```


### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

For development and testing, install the additional tools:

```bash
pip install pytest ruff
```

### 4. Run the database

```bash
python main.py
```

The application starts an interactive command-line interface.

By default, the database uses `data.db` as its persistent storage file. The storage file is created automatically when needed.

## Supported Commands

Commands are case-insensitive. Keys and values are handled according to the command syntax.

### 1. Basic Key-Value Operations

| Command | Description | Example |
|---|---|---|
| `SET key value` | Store or update a key. | `SET name Agraj` |
| `GET key` | Retrieve a value. | `GET name` |
| `DEL key` | Delete a key. | `DEL name` |
| `EXISTS key` | Check whether a key exists. | `EXISTS name` |

Example:

```text
SET name Agraj
OK

GET name
Agraj

EXISTS name
1

DEL name
1

GET name
(nil)
```

### 2. Batch Operations

| Command | Description | Example |
|---|---|---|
| `MSET key value [key value ...]` | Store multiple key-value pairs. | `MSET name Agraj language Python` |
| `MGET key [key ...]` | Retrieve multiple values. | `MGET name language` |

Example:

```text
MSET name Agraj language Python
OK

MGET name language
["Agraj", "Python"]
```

### 3. Range Queries

| Command | Description | Example |
|---|---|---|
| `RANGE start end` | Retrieve keys within an inclusive lexicographical range. | `RANGE a z` |

Example:

```text
SET apple fruit
SET banana fruit
SET carrot vegetable

RANGE apple carrot
["apple", "banana", "carrot", "END"]
```

An empty start or end value can be used as an open range boundary, according to the implementation.

### 4. Key Expiration

| Command | Description | Example |
|---|---|---|
| `EXPIRE key seconds` | Set a key's expiration time. | `EXPIRE session 60` |
| `TTL key` | Retrieve the remaining lifetime of a key. | `TTL session` |

Example:

```text
SET session active
OK

EXPIRE session 60
1

TTL session
59

GET session
active
```

Expired keys are removed lazily when accessed or checked by the index.

### 5. Hash Operations

Hashes allow multiple field-value pairs to be stored under one key.

| Command | Description | Example |
|---|---|---|
| `HSET key field value` | Create or update a hash field. | `HSET user name Agraj` |
| `HGET key field` | Retrieve a hash field. | `HGET user name` |
| `HGETALL key` | Retrieve all fields and values. | `HGETALL user` |

Example:

```text
HSET user name Agraj
HSET user language Python

HGET user name
Agraj

HGETALL user
[["name", "Agraj"], ["language", "Python"]]
```

### 6. List Operations

Lists maintain ordered collections of values.

| Command | Description | Example |
|---|---|---|
| `LPUSH key value [value ...]` | Insert elements at the beginning. | `LPUSH tasks task1 task2` |
| `RPUSH key value [value ...]` | Insert elements at the end. | `RPUSH tasks task1 task2` |
| `LRANGE key start stop` | Retrieve a range of list elements. | `LRANGE tasks 0 -1` |
| `LPOP key` | Remove and return the first element. | `LPOP tasks` |
| `RPOP key` | Remove and return the last element. | `RPOP tasks` |

Example:

```text
RPUSH tasks task1 task2 task3
3

LRANGE tasks 0 -1
["task1", "task2", "task3"]

LPOP tasks
task1

RPOP tasks
task3

LRANGE tasks 0 -1
["task2"]
```

### 7. Numeric Operations

| Command | Description | Example |
|---|---|---|
| `INCR key` | Increment a numeric value by one. | `INCR counter` |
| `DECR key` | Decrement a numeric value by one. | `DECR counter` |

Example:

```text
SET counter 10

INCR counter
11

DECR counter
10
```

### 8. Transactions

Transactions allow multiple database operations to be grouped together.

| Command | Description |
|---|---|
| `BEGIN` | Start a transaction. |
| `COMMIT` | Persist all transaction operations. |
| `ABORT` | Discard transaction changes and restore the original state. |

Example:

```text
SET balance 100

BEGIN
OK

INCR balance
101

SET status active
OK

COMMIT
OK
```

To discard changes:

```text
BEGIN
OK

SET balance 500
OK

ABORT
OK

GET balance
100
```

The implementation supports one active transaction at a time and uses a working copy of the in-memory index to support rollback.

### 9. Database Management

| Command | Description |
|---|---|
| `FLUSHDB` | Remove all database data. |
| `EXIT` | Exit the interactive CLI. |

Example:

```text
FLUSHDB
OK

EXIT
```

**Warning:** `FLUSHDB` permanently removes all currently stored database data when committed to persistent storage.

## Storage and Persistence

The database uses an **append-only operation log** to persist changes.

Instead of rewriting the entire database whenever a value changes, the storage component appends a record describing each operation.

Records are serialized as JSON Lines (JSONL), with one JSON record per line.

For example:

```json
["SET", "name", "Agraj"]
["RPUSH", "tasks", ["task1", "task2"]]
["LPOP", "tasks"]
["DEL", "name"]
```

### How Persistence Works

1. A command is received through the CLI.
2. The command handler validates and dispatches the operation.
3. The database engine creates an operation record.
4. The record is appended to persistent storage.
5. The in-memory index is updated.

During application startup:

1. The storage component reads the operation log.
2. Stored records are replayed in chronological order.
3. The database index is reconstructed.
4. The database becomes ready to accept commands.

This approach allows the database to recover its state without requiring a separate snapshot.

### Transaction Persistence

During a transaction, operations are buffered instead of immediately written to storage.

- `BEGIN` creates a working copy of the current index.
- Database operations modify the working copy and add records to the transaction buffer.
- `COMMIT` writes the buffered records to persistent storage.
- `ABORT` discards the buffered records and restores the original index.

The transaction implementation provides in-process rollback. It does not provide full crash-safe atomicity for partially written storage batches or isolation between concurrent clients.

## Testing

The project uses `pytest` for automated testing.

Run the entire test suite:

```bash
pytest -v
```

Run tests for an individual component:

```bash
pytest tests/test_index.py -v
pytest tests/test_storage.py -v
pytest tests/test_engine.py -v
pytest tests/test_commands.py -v
pytest tests/test_cli.py -v
```

The test suite covers the database's core functionality, including:

- Index operations and data structures.
- Storage serialization and recovery.
- Key-value and batch operations.
- Expiration and TTL behavior.
- Hash and list operations.
- Numeric operations.
- Transaction handling.
- Append-only persistence across database restarts.
- Command parsing and CLI behavior.

## Code Quality

This project uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting.

Check for linting issues:

```bash
ruff check .
```

Check code formatting:

```bash
ruff format --check .
```

Automatically fix supported linting issues:

```bash
ruff check . --fix
```

Format Python files:

```bash
ruff format .
```

## Continuous Integration

GitHub Actions automatically runs the project's quality checks and tests.

The workflow is located at:

```text
.github/workflows/tests.yml
```

### Workflow Triggers

- **Push:** Runs when commits are pushed.
- **Pull Request:** Runs when a pull request is opened or updated.
- **Manual Trigger:** Can be started manually through GitHub Actions using the `workflow_dispatch` event.

### CI Checks

The workflow performs the following steps:

1. Checks out the repository.
2. Sets up Python.
3. Installs project dependencies and development tools.
4. Runs Ruff linting.
5. Checks code formatting.
6. Executes the complete pytest suite.

A successful workflow run indicates that all configured quality checks and automated tests have passed.

## Technologies Used

- **Python:** Core implementation language.
- **JSON / JSONL:** Persistent operation-log serialization.
- **pytest:** Automated testing framework.
- **Ruff:** Python linting and formatting.
- **GitHub Actions:** Continuous integration.

## Learning Objectives

This project was developed to explore fundamental database engineering concepts through practical implementation.

Key concepts include:

- Designing a custom in-memory indexing structure.
- Implementing append-only persistent storage.
- Reconstructing database state through log replay.
- Managing multiple data structures and data types.
- Handling key expiration and lazy deletion.
- Implementing transaction buffering and rollback.
- Separating storage, indexing, engine, and command-processing responsibilities.
- Testing persistence and recovery behavior.

## Future Improvements

Potential extensions include:

- Database snapshots and log compaction.
- More efficient indexing structures.
- Improved transaction durability and isolation.
- Concurrent client support.
- Network-based client-server communication.
- Additional data structures and commands.
- Performance benchmarking and profiling.

## License

[MIT License](LICENSE)