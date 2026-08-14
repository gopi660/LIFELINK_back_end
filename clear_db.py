import psycopg2

def clear_all_data():
    try:
        conn = psycopg2.connect('postgresql://lifelink:pgopi%406369@127.0.0.1:5432/lifelink')
        cur = conn.cursor()
        
        # Truncate all tables and reset primary key auto-increment sequences
        cur.execute("""
            TRUNCATE users, donor_profiles, blood_requests, notifications, donor_responses, donation_histories RESTART IDENTITY CASCADE;
        """)
        conn.commit()
        print("[SUCCESS] All sample users, donors, requests, and notifications have been deleted.")
        
        # Check counts
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
        tables = cur.fetchall()
        print("\nCurrent Table Row Counts:")
        for (t,) in tables:
            cur.execute(f'SELECT COUNT(*) FROM "{t}";')
            count = cur.fetchone()[0]
            print(f'  • Table: {t:<20} | Rows: {count}')
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[ERROR] Failed to clear database: {e}")

if __name__ == '__main__':
    clear_all_data()
