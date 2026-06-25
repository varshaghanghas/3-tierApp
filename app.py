import os
import time
from flask import Flask
from redis import Redis
import psycopg2

app = Flask(__name__)

# Connect to Redis
cache = Redis(host=os.environ.get('REDIS_HOST', 'cache'), port=6379)

# A clean function helper to generate fresh database socket handles on demand
def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('DB_HOST', 'db'),
        database=os.environ.get('DB_NAME', 'app_db'),
        user=os.environ.get('DB_USER', 'postgres'),
        password=os.environ.get('DB_PASSWORD', 'secure_password')
    )

# Simple DB Initialization
def init_db():
    # Wrap connection instantiation inside a local retry loop to survive initialization racing
    retries = 5
    while retries > 0:
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('CREATE TABLE IF NOT EXISTS visits (id SERIAL PRIMARY KEY, ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP);')
            conn.commit()
            cur.close()
            conn.close()
            break
        except Exception as e:
            retries -= 1
            print(f"Database not ready yet, retrying... ({retries} left)")
            time.sleep(2)


def get_hit_count():
    retries = 5
    while True:
        try:
            return cache.incr('hits')
        except Exception as exc:
            if retries == 0:
                raise exc
            retries -= 1
            time.sleep(0.5)

@app.route('/')
def hello():
    count = get_hit_count()
    
    # FIX: We dynamically request a new socket from the database container here!
    # If the DB crashed and restarted, this will connect cleanly to the new instance.
    try:

        # Log to PostgreSQL
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('INSERT INTO visits DEFAULT VALUES;')
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Database logging failed: {e}")
        return f"[V2 Production Engine] Viewed {count} times. (Database log failed!)"
    
    # Updated output message text string
    return f"[V2 Production Engine] Hello from Docker Compose! This page has been viewed {count} times.\n"

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
