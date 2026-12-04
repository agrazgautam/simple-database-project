"""main.py"""

from database.cli import CLI
from database.commands import CommandHandler
from database.engine import DatabaseEngine


# main function
def main():
    """Initialize and run the database application."""

    database = DatabaseEngine("data.db")

    try:
        command_handler = CommandHandler(database)
        cli = CLI(command_handler)

        cli.run()

    finally:
        database.close()


if __name__ == "__main__":
    main()
