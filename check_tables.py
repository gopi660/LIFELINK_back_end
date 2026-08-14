import psycopg2

try:
    conn = psycopg2.connect('postgresql://lifelink:pgopi%406369@127.0.0.1:5432/lifelink')
    cur = conn.cursor()
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """)
    tables = cur.fetchall()
    print('========================================')
    print('PostgreSQL Database: "lifelink"')
    print(f'Total Tables Found: {len(tables)}')
    print('========================================')
    for (t,) in tables:
        cur.execute(f'SELECT COUNT(*) FROM "{t}";')
        count = cur.fetchone()[0]
        print(f'  • Table: {t:<20} | Row Count: {count}')
    print('========================================')
    conn.close()
except Exception as e:
    print(f"Error checking tables: {e}")
