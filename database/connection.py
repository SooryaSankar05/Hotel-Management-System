"""MySQL connection management with context-manager support."""

from contextlib import contextmanager
from typing import Generator, Optional

import mysql.connector
from mysql.connector import MySQLConnection
from mysql.connector.cursor import MySQLCursor

from utils.config import get_db_config

_db_instance: Optional["DatabaseManager"] = None


class DatabaseManager:
    """Singleton-style database manager for shared connections."""

    def __init__(self) -> None:
        self._config = get_db_config()
        self._connection: Optional[MySQLConnection] = None

    def connect(self) -> MySQLConnection:
        if self._connection is None or not self._connection.is_connected():
            self._connection = mysql.connector.connect(
                host=self._config.host,
                user=self._config.user,
                password=self._config.password,
                database=self._config.database,
                port=self._config.port,
                autocommit=False,
            )
        return self._connection

    def cursor(self) -> MySQLCursor:
        return self.connect().cursor(dictionary=False)

    def commit(self) -> None:
        if self._connection and self._connection.is_connected():
            self._connection.commit()

    def rollback(self) -> None:
        if self._connection and self._connection.is_connected():
            self._connection.rollback()

    def close(self) -> None:
        if self._connection and self._connection.is_connected():
            self._connection.close()
        self._connection = None

    @contextmanager
    def transaction(self) -> Generator[MySQLCursor, None, None]:
        cursor = self.cursor()
        try:
            yield cursor
            self.commit()
        except Exception:
            self.rollback()
            raise
        finally:
            cursor.close()


def get_db() -> DatabaseManager:
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseManager()
    return _db_instance
