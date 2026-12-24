import sys

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database.db import get_engine


def main():
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
    except (SQLAlchemyError, RuntimeError) as error:
        print(f"DB 연결 실패: {getattr(error, 'orig', error)}", file=sys.stderr)
        return 1
    print("DB 연결 정상")
    return 0


if __name__ == "__main__":
    sys.exit(main())
