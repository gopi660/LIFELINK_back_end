import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

LOCAL_URL = 'postgresql://lifelink:pgopi%406369@127.0.0.1:5432/lifelink'
NEON_URL = os.environ.get('DATABASE_URL')

# Order of table migration respecting Foreign Key constraints
TABLES_IN_ORDER = [
    'users',
    'donor_profiles',
    'blood_requests',
    'donor_responses',
    'notifications',
    'donation_histories'
]

def migrate():
    print("=== MIGRATING DATA FROM LOCAL POSTGRES TO NEON POSTGRES ===")
    if not NEON_URL:
        print("[ERROR] DATABASE_URL not set in .env")
        return

    local_conn = psycopg2.connect(LOCAL_URL)
    local_cur = local_conn.cursor(cursor_factory=RealDictCursor)

    neon_conn = psycopg2.connect(NEON_URL)
    neon_cur = neon_conn.cursor()

    try:
        # Step 1: Truncate existing Neon tables with CASCADE
        print("\n1. Clearing existing tables on Neon...")
        for table in reversed(TABLES_IN_ORDER):
            neon_cur.execute(f'TRUNCATE TABLE "{table}" CASCADE;')
        neon_conn.commit()
        print("   [OK] Tables cleared on Neon.")

        # Step 2: Copy rows from Local to Neon
        print("\n2. Copying rows from Local to Neon...")
        for table in TABLES_IN_ORDER:
            local_cur.execute(f'SELECT * FROM "{table}";')
            rows = local_cur.fetchall()
            print(f"   * Migrating '{table}': {len(rows)} rows found locally")

            if not rows:
                continue

            columns = list(rows[0].keys())
            cols_str = ', '.join([f'"{c}"' for c in columns])
            vals_placeholders = ', '.join(['%s'] * len(columns))
            insert_query = f'INSERT INTO "{table}" ({cols_str}) VALUES ({vals_placeholders});'

            for row in rows:
                values = [row[col] for col in columns]
                neon_cur.execute(insert_query, values)
            
            neon_conn.commit()

            # Update PostgreSQL sequence to prevent primary key collision on next insert
            try:
                seq_query = f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), COALESCE(MAX(id), 1)) FROM \"{table}\";"
                neon_cur.execute(seq_query)
                neon_conn.commit()
            except Exception as seq_err:
                neon_conn.rollback()
                print(f"     (Note on sequence reset for {table}: {seq_err})")

            print(f"   [OK] Successfully migrated {len(rows)} rows to table '{table}' on Neon.")

        print("\n=== MIGRATION COMPLETED SUCCESSFULLY! ===")

    except Exception as e:
        neon_conn.rollback()
        print(f"\n[ERROR] Migration failed: {e}")
    finally:
        local_conn.close()
        neon_conn.close()

if __name__ == '__main__':
    migrate()
