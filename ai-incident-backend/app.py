from flask import Flask, jsonify, Response
from flask_cors import CORS
import psycopg2
import psycopg2.extras
from prometheus_client import Gauge, generate_latest, CONTENT_TYPE_LATEST

# 1. Créer l'app EN PREMIER, avant toute route qui l'utilise
app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    'host': 'host.docker.internal',
    'database': 'incident_analyst_db',
    'user': 'postgres',
    'password': 'admin123',
    'port': 5432
}

def get_db_connection():
    conn = psycopg2.connect(**DB_CONFIG)
    conn.set_client_encoding('UTF8')
    return conn

# 2. Déclarations Prometheus (peuvent venir ici, avant ou après les routes classiques)
logs_processed_total = Gauge(
    'logs_processed_total',
    'Nombre total de logs traités par le pipeline'
)
incidents_detected_total = Gauge(
    'incidents_detected_total',
    'Nombre total d\'incidents détectés'
)
incidents_critical_total = Gauge(
    'incidents_critical_total',
    'Nombre total d\'incidents critiques'
)

def update_metrics():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM incidents;")
    logs_processed_total.set(cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM incidents WHERE incident = true;")
    incidents_detected_total.set(cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM incidents WHERE severite = 'critique' AND incident = true;")
    incidents_critical_total.set(cur.fetchone()[0])
    cur.close()
    conn.close()

# 3. Toutes les routes, maintenant que "app" existe déjà
@app.route('/metrics')
def metrics():
    update_metrics()
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

@app.route('/api/incidents', methods=['GET'])
def get_incidents():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute("""
            SELECT 
                id, incident, type, severite, resume,
                log_line, root_cause, impact,
                attack_scenario, recommandations,
                TO_CHAR(created_at, 'YYYY-MM-DD HH24:MI:SS') as created_at,
                format
            FROM incidents
            ORDER BY created_at DESC
        """)
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(list(data))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute("""
            SELECT
                COUNT(*) as total,
                COUNT(*) FILTER (WHERE incident = true) as incidents,
                COUNT(*) FILTER (WHERE severite = 'critique') as critiques,
                COUNT(*) FILTER (WHERE severite = 'haute') as hautes,
                COUNT(*) FILTER (WHERE incident = false) as ignores
            FROM incidents
        """)
        stats = cursor.fetchone()
        cursor.close()
        conn.close()
        return jsonify(dict(stats))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 4. Le lancement du serveur, tout en bas
if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5000)