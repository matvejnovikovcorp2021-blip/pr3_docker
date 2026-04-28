from flask import Flask, jsonify
import os
import sys
import time

# Принудительно включаем немедленный вывод
sys.stdout.reconfigure(line_buffering=True)

print("🚀 Starting application...", flush=True)

try:
    import redis
    import mysql.connector
    import psycopg2
    from psycopg2.extras import RealDictCursor
    print("✅ All modules imported successfully", flush=True)
except Exception as e:
    print(f"❌ Import error: {e}", flush=True)

app = Flask(__name__)

# Получаем тип БД из переменной окружения
DB_TYPE = os.getenv('DB_TYPE', 'none')
print(f"📊 DB_TYPE = {DB_TYPE}", flush=True)

# Инициализация клиентов БД
redis_client = None
mysql_conn = None
pg_conn = None

def init_databases():
    global redis_client, mysql_conn, pg_conn
    
    print("\n" + "="*50, flush=True)
    print("🔧 INITIALIZING DATABASES", flush=True)
    print("="*50, flush=True)
    
    # Даем немного времени БД
    time.sleep(5)
    
    # Подключение к Redis
    print("\n📡 Connecting to Redis...", flush=True)
    if DB_TYPE in ['redis', 'all']:
        try:
            redis_host = os.getenv('REDIS_HOST', 'redis')
            redis_port = int(os.getenv('REDIS_PORT', 6379))
            print(f"   Host: {redis_host}:{redis_port}", flush=True)
            
            redis_client = redis.Redis(
                host=redis_host,
                port=redis_port,
                decode_responses=True
            )
            redis_client.ping()
            print("   ✅ Redis CONNECTED!", flush=True)
        except Exception as e:
            print(f"   ❌ Redis error: {e}", flush=True)
    else:
        print("   ⏭️  Skipped (not configured)", flush=True)
    
    # Подключение к MySQL
    print("\n📡 Connecting to MySQL...", flush=True)
    if DB_TYPE in ['mysql', 'all']:
        try:
            mysql_host = os.getenv('MYSQL_HOST', 'mysql')
            mysql_user = os.getenv('MYSQL_USER', 'root')
            mysql_password = os.getenv('MYSQL_PASSWORD', 'mysql123')
            mysql_db = os.getenv('MYSQL_DATABASE', 'appdb')
            print(f"   Host: {mysql_host}", flush=True)
            print(f"   User: {mysql_user}", flush=True)
            print(f"   Database: {mysql_db}", flush=True)
            
            mysql_conn = mysql.connector.connect(
                host=mysql_host,
                user=mysql_user,
                password=mysql_password,
                database=mysql_db
            )
            if mysql_conn.is_connected():
                print("   ✅ MySQL CONNECTED!", flush=True)
        except Exception as e:
            print(f"   ❌ MySQL error: {e}", flush=True)
    else:
        print("   ⏭️  Skipped (not configured)", flush=True)
    
    # Подключение к PostgreSQL
    print("\n📡 Connecting to PostgreSQL...", flush=True)
    if DB_TYPE in ['postgres', 'all']:
        try:
            pg_host = os.getenv('POSTGRES_HOST', 'postgres')
            pg_user = os.getenv('POSTGRES_USER', 'postgres')
            pg_password = os.getenv('POSTGRES_PASSWORD', 'postgres123')
            pg_db = os.getenv('POSTGRES_DB', 'appdb')
            print(f"   Host: {pg_host}", flush=True)
            print(f"   User: {pg_user}", flush=True)
            print(f"   Database: {pg_db}", flush=True)
            
            pg_conn = psycopg2.connect(
                host=pg_host,
                user=pg_user,
                password=pg_password,
                database=pg_db
            )
            print("   ✅ PostgreSQL CONNECTED!", flush=True)
        except Exception as e:
            print(f"   ❌ PostgreSQL error: {e}", flush=True)
    else:
        print("   ⏭️  Skipped (not configured)", flush=True)
    
    print("\n" + "="*50, flush=True)
    print("🏁 DATABASE INITIALIZATION COMPLETE", flush=True)
    print("="*50 + "\n", flush=True)

@app.route('/')
def home():
    status = {
        'message': 'Hello, Docker!',
        'db_type': DB_TYPE,
        'databases': {}
    }
    
    if redis_client:
        try:
            redis_client.set('test', 'working')
            status['databases']['redis'] = 'connected'
        except Exception as e:
            status['databases']['redis'] = f'error: {str(e)}'
    else:
        status['databases']['redis'] = 'not initialized'
    
    if mysql_conn and mysql_conn.is_connected():
        status['databases']['mysql'] = 'connected'
    else:
        status['databases']['mysql'] = 'not connected'
    
    if pg_conn and pg_conn.closed == 0:
        status['databases']['postgresql'] = 'connected'
    else:
        status['databases']['postgresql'] = 'not connected'
    
    return jsonify(status)

@app.route('/redis')
def test_redis():
    if not redis_client:
        return jsonify({'error': 'Redis not configured'}), 400
    
    redis_client.incr('visits')
    visits = redis_client.get('visits')
    return jsonify({'visits': int(visits)})

# Инициализация при старте
init_databases()

if __name__ == '__main__':
    print("\n" + "🌐"*30, flush=True)
    print("RUNNING FLASK SERVER ON http://0.0.0.0:5000", flush=True)
    print("🌐"*30 + "\n", flush=True)
    
    app.run(host='0.0.0.0', port=5000, debug=False)