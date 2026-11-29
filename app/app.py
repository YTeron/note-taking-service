import os
import psycopg2
from flask import Flask, render_template_string

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "123")

PAGE = """
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Статус БД</title>
  <style>
    body { font-family: system-ui, sans-serif; background:#f4f6f8; margin:0;
           display:flex; align-items:center; justify-content:center; height:100vh; }
    .card { background:#fff; border-radius:12px; padding:32px 40px;
            box-shadow:0 4px 20px rgba(0,0,0,.08); min-width:360px; }
    h1 { margin:0 0 20px; font-size:20px; color:#333; }
    .status { display:flex; align-items:center; gap:10px; font-size:18px;
              font-weight:600; margin-bottom:20px; }
    .dot { width:12px; height:12px; border-radius:50%; }
    .ok .dot { background:#22c55e; }
    .ok { color:#16a34a; }
    .fail .dot { background:#ef4444; }
    .fail { color:#dc2626; }
    table { border-collapse:collapse; width:100%; font-size:15px; }
    td { padding:8px 0; border-bottom:1px solid #eee; }
    td:first-child { color:#666; width:40%; }
    td:last-child { color:#111; font-weight:500; text-align:right; }
    .err { margin-top:16px; padding:10px 12px; background:#fee2e2;
           color:#991b1b; border-radius:8px; font-size:13px;
           word-break:break-word; }
    .refresh { display:inline-block; margin-top:20px; font-size:13px;
               color:#2563eb; text-decoration:none; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Статус подключения к PostgreSQL</h1>

    {% if connected %}
      <div class="status ok"><span class="dot"></span> Подключено</div>
      <table>
        <tr><td>База данных</td><td>{{ db_name }}</td></tr>
        <tr><td>Порт</td><td>{{ db_port }}</td></tr>
        <tr><td>Хост</td><td>{{ db_host }}</td></tr>
        <tr><td>Пользователь</td><td>{{ db_user }}</td></tr>
        <tr><td>Версия</td><td>{{ version }}</td></tr>
      </table>
    {% else %}
      <div class="status fail"><span class="dot"></span> Не подключено</div>
      <table>
        <tr><td>База данных</td><td>{{ db_name }}</td></tr>
        <tr><td>Порт</td><td>{{ db_port }}</td></tr>
        <tr><td>Хост</td><td>{{ db_host }}</td></tr>
      </table>
      <div class="err">{{ error }}</div>
    {% endif %}

    <a class="refresh" href="/">↻ Обновить</a>
  </div>
</body>
</html>
"""

def check_db():
    try:
        conn = psycopg2.connect(
            host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
            user=DB_USER, password=DB_PASSWORD, connect_timeout=3,
        )
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()[0]
        cur.close()
        conn.close()
        return True, version, None
    except Exception as e:
        return False, None, str(e)

@app.route("/")
def index():
    connected, version, error = check_db()
    return render_template_string(
        PAGE,
        connected=connected,
        version=version,
        error=error,
        db_name=DB_NAME,
        db_port=DB_PORT,
        db_host=DB_HOST,
        db_user=DB_USER,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)