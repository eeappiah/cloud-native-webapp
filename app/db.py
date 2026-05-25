import os
import time
import mysql.connector
from mysql.connector import Error
from logger import get_logger

logger = get_logger(__name__)

DB_CONFIG = {
    "host":               os.getenv("DB_HOST", "localhost"),
    "port":               int(os.getenv("DB_PORT", "3306")),
    "database":           os.getenv("DB_NAME", "webapp"),
    "user":               os.getenv("DB_USER", "webappuser"),
    "password":           os.getenv("DB_PASSWORD", ""),
    "connection_timeout": 5,
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def init_db():
    """Create the visits table if it does not exist."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS visits (
            id         INT AUTO_INCREMENT PRIMARY KEY,
            visited_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()
    logger.info("Database initialised")
    
def init_db_with_retry():
    """Retry DB init on startup - the DB container may not be ready yet."""
    for attempt in range(5):
        try:
            init_db()
            return
        except Error as exc:
            wait = 2 ** attempt
            logger.info(
                "DB not ready (attempt %d/5), retrying in %ds - %s",
                attempt + 1, wait, exc
            )
            time.sleep(wait)