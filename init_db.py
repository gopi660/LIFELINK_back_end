import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

try:
    # Connect as postgres superuser
    conn = psycopg2.connect(
        host='127.0.0.1',
        port=5432,
        user='postgres',
        password='pgopi@6369',
        dbname='postgres'
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()

    # Check if database 'lifelink' exists
    cursor.execute("SELECT 1 FROM pg_database WHERE datname='lifelink';")
    if not cursor.fetchone():
        cursor.execute("CREATE DATABASE lifelink;")
        print("[+] Created PostgreSQL database 'lifelink'")
    else:
        print("[=] PostgreSQL database 'lifelink' already exists")

    # Check if user 'lifelink' exists
    cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='lifelink';")
    if not cursor.fetchone():
        cursor.execute("CREATE USER lifelink WITH PASSWORD 'pgopi@6369';")
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE lifelink TO lifelink;")
        cursor.execute("ALTER DATABASE lifelink OWNER TO lifelink;")
        print("[+] Created PostgreSQL user 'lifelink' with privileges")
    else:
        # Update password just in case
        cursor.execute("ALTER USER lifelink WITH PASSWORD 'pgopi@6369';")
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE lifelink TO lifelink;")
        print("[=] Updated PostgreSQL user 'lifelink' privileges")

    cursor.close()
    conn.close()
    print("[SUCCESS] PostgreSQL environment configured properly!")

except Exception as e:
    print(f"[ERROR] Failed to initialize PostgreSQL database: {e}")
