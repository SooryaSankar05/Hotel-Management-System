from database.connection import get_db
from utils.config import get_db_config


def reset_test_database() -> None:
    # This deletes every booking, so never run it on the real database.
    if not get_db_config().database.endswith("_test"):
        raise RuntimeError("Set DB_NAME to a database ending in _test to run tests.")
    with get_db().transaction() as cursor:
        cursor.execute("DELETE FROM food_order")
        cursor.execute("DELETE FROM guest")
        cursor.execute("UPDATE room SET Status = 'Vacant'")
