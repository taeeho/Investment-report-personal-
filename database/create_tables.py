from database.db import get_engine
from database.tables import metadata


def create_tables():
    metadata.create_all(get_engine())


if __name__ == "__main__":
    create_tables()
