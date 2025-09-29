"""Database connection management"""

import logging
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import SimpleConnectionPool

from ..config import settings

logger = logging.getLogger(__name__)

# Connection pool
_connection_pool: SimpleConnectionPool | None = None


def init_db() -> None:
    """Initialize database connection pool"""
    global _connection_pool

    if _connection_pool is None:
        try:
            _connection_pool = SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                host=settings.postgres_host,
                port=settings.postgres_port,
                database=settings.postgres_db,
                user=settings.postgres_user,
                password=settings.postgres_password,
            )
            logger.info("Database connection pool initialized")

            # Test connection and enable pgvector
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
                    conn.commit()
                    logger.info("pgvector extension enabled")

        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise


@contextmanager
def get_db_connection():
    """Get a database connection from the pool"""
    if _connection_pool is None:
        init_db()

    conn = _connection_pool.getconn()
    try:
        yield conn
    finally:
        _connection_pool.putconn(conn)


def close_db() -> None:
    """Close all database connections"""
    global _connection_pool
    if _connection_pool is not None:
        _connection_pool.closeall()
        _connection_pool = None
        logger.info("Database connections closed")