import os
from flask import Flask, jsonify, render_template_string
from mysql.connector import Error
from prometheus_flask_exporter import PrometheusMetrics

from logger import get_logger
from db import get_connection, init_db_with_retry

logger = get_logger(__name__)

app = Flask(__name__)
metrics = PrometheusMetrics(app)
metrics.info("app_info", "Application info", version=os.getenv("APP_VERSION", "dev"))

TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>cloud-native-webapp</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: #0f172a;
      color: #e2e8f0;
    }

    .card {
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 16px;
      padding: 3rem;
      text-align: center;
      width: 90%;
      max-width: 440px;
    }

    h1 {
      font-size: 2.5rem;
      color: #38bdf8;
      margin-bottom: 2rem;
    }

    .row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 0.7rem 0;
      border-bottom: 1px solid #1e293b;
      font-size: 0.95rem;
    }

    .row:last-child { border-bottom: none; }

    .label { color: #64748b; }

    .value { color: #f1f5f9; font-weight: 500; }

    .badge {
      display: inline-block;
      padding: 0.2rem 0.7rem;
      border-radius: 20px;
      font-size: 0.8rem;
      font-weight: 500;
    }

    .badge-green { background: #052e16; color: #34d399; }
    .badge-red   { background: #2d0a0a; color: #f87171; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Hello, World!</h1>

    <div class="row">
      <span class="label">Pod</span>
      <span class="value">{{ pod }}</span>
    </div>

    <div class="row">
      <span class="label">Version</span>
      <span class="value">{{ version }}</span>
    </div>

    <div class="row">
      <span class="label">Total visits</span>
      <span class="value">{{ visits if visits is not none else "unavailable" }}</span>
    </div>

    <div class="row">
      <span class="label">Database</span>
      {% if db_ok %}
        <span class="badge badge-green">connected</span>
      {% else %}
        <span class="badge badge-red">unavailable</span>
      {% endif %}
    </div>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    visits = None
    db_ok  = False

    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute("INSERT INTO visits (visited_at) VALUES (NOW())")
        conn.commit()
        cur.execute("SELECT COUNT(*) FROM visits")
        visits = cur.fetchone()[0]
        cur.close()
        conn.close()
        db_ok = True
    except Error as exc:
        logger.warning("DB unavailable on /: %s", exc)

    return render_template_string(
        TEMPLATE,
        pod=os.getenv("HOSTNAME", "local"),
        version=os.getenv("APP_VERSION", "dev"),
        visits=visits,
        db_ok=db_ok,
    )

@app.route("/healthz")
@metrics.do_not_track()
def health():
    """
    Liveness probe.
    Returns 200 as long as the process is alive.
    If this fails, Kubernetes restarts the pod.
    """
    return jsonify({"status": "ok"}), 200

@app.route("/readyz")
@metrics.do_not_track()
def ready():
    """
    Readiness probe.
    Kubernetes calls this before sending traffic to this pod.
    Returns 503 when the DB is unreachable so the pod is
    removed from the load balancer until the DB comes back.
    """
    try:
        conn = get_connection()
        conn.ping(reconnect=False)
        conn.close()
        return jsonify({"status": "ready", "db": "connected"}), 200
    except Error as exc:
        logger.warning("Readiness check failed: %s", exc)
        return jsonify({"status": "not ready", "db": "unreachable"}), 503

@app.route("/version")
def version():
    """Returns the running version. Used to verify a GitOps deploy worked."""
    return jsonify({"version": os.getenv("APP_VERSION", "dev")}), 200

if __name__ == "__main__":
    init_db_with_retry()
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
