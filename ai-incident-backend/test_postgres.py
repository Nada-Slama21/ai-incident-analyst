import psycopg2
import traceback

print("START TEST")

try:
    conn = psycopg2.connect(
        host="127.0.0.1",
        database="incident_analyst_db",
        user="postgres",
        password="postgres123",
        port=5432
    )

    print("CONNEXION OK")
    conn.close()

except Exception as e:
    print("ERREUR TYPE:", type(e))
    traceback.print_exc()