import os
from sqlalchemy import create_engine, text
from config import get_settings
from urllib.parse import urlparse


def get_postgres_server_url(database_url: str) -> str:
    """Extract server URL without database name"""
    parsed = urlparse(database_url)
    # Reconstruct URL with 'postgres' as default database
    return f"{parsed.scheme}://{parsed.netloc}/postgres"


# Function to create the database if it does not exist
def create_database():
    """
    Attempts to create the database if it doesn't exist.
    This function is safe to call even if the database already exists or PostgreSQL is not available.
    """
    settings = get_settings()
    database_name = settings.DATABASE_NAME
    
    try:
        # Create engine to connect to PostgreSQL server (using 'postgres' database)
        server_url = get_postgres_server_url(settings.DATABASE_URL)
        engine = create_engine(
            server_url,
            isolation_level="AUTOCOMMIT",
            pool_pre_ping=True,
            connect_args={"connect_timeout": 5}  # 5 second timeout
        )
        
        # Connect to PostgreSQL server and drop database if in test mode
        if os.getenv("ENV") == "test":
            try:
                with engine.connect() as connection:
                    # Terminate existing connections to the database
                    connection.execute(
                        text(f"""
                        SELECT pg_terminate_backend(pg_stat_activity.pid)
                        FROM pg_stat_activity
                        WHERE pg_stat_activity.datname = '{database_name}'
                        AND pid <> pg_backend_pid();
                        """)
                    )
                    connection.execute(
                        text(f"DROP DATABASE IF EXISTS {database_name}"))
                    print(f"Database '{database_name}' dropped (test mode).")
            except Exception as e:
                print(f"Warning: Error dropping database: {e}")

        # Create the database if it does not exist
        try:
            with engine.connect() as connection:
                # Check if database exists first
                result = connection.execute(
                    text(f"""
                    SELECT 1 FROM pg_database WHERE datname = '{database_name}'
                    """)
                )
                exists = result.fetchone() is not None
                
                if not exists:
                    connection.execute(
                        text(f"CREATE DATABASE {database_name}"))
                    print(f"Database '{database_name}' created successfully.")
                else:
                    print(f"Database '{database_name}' already exists.")
        except Exception as e:
            # If the database already exists, this exception is expected
            error_msg = str(e).lower()
            if "already exists" in error_msg or "duplicate" in error_msg:
                print(f"Database '{database_name}' already exists.")
            else:
                # Re-raise the exception so caller can handle it
                raise
    except Exception as e:
        # Re-raise connection errors so they can be handled by the caller
        error_msg = str(e).lower()
        if "connection" in error_msg or "role" in error_msg or "does not exist" in error_msg:
            raise ConnectionError(
                f"Cannot connect to PostgreSQL. "
                f"Make sure PostgreSQL is running and the user/role exists. "
                f"Error: {e}"
            ) from e
        raise


# Main execution to create the database and tables
if __name__ == "__main__":
    # Create the database if it does not exist
    create_database()
