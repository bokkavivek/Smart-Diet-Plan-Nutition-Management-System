import psycopg2

conn = psycopg2.connect(dbname="postgres", user="postgres",
                        password="vivek2006", host="localhost", port=5432)
conn.autocommit = True
cur = conn.cursor()
cur.execute("SELECT 1 FROM pg_database WHERE datname = 'diet_app'")
if cur.fetchone() is None:
    cur.execute("CREATE DATABASE diet_app")
    print("Created database diet_app")
else:
    print("diet_app already exists")
cur.close()
conn.close()