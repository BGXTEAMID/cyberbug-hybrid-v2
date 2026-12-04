from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.core.database import initialize, connect
from app.api.routes import router
from app.api.evidence import router as evidence_router

app = FastAPI(title="CyberBug Hybrid V2", version="2.0.0")

app.include_router(router, prefix="/api")
app.include_router(evidence_router, prefix="/api")

@app.on_event("startup")
def startup():
    initialize()

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """
    <!DOCTYPE html>
    <html>
    <head>
      <meta name="viewport" content="width=device-width,initial-scale=1">
      <title>CyberBug Hybrid V2</title>
      <style>
        body {background:#101827;color:#e5e7eb;font-family:Arial;
              margin:0;padding:22px}
        h1 {color:#38bdf8}
        .card {background:#1e293b;padding:18px;margin:12px 0;
               border-radius:12px}
        a {color:#38bdf8}
        .number {font-size:30px;font-weight:bold}
      </style>
    </head>
    <body>
      <h1>CyberBug Hybrid V2</h1>
      <p>Authorized Security Assessment Platform</p>
      <div class="card">
        <h3>Targets</h3><div id="targets" class="number">...</div>
      </div>
      <div class="card">
        <h3>Findings</h3><div id="findings" class="number">...</div>
      </div>
      <div class="card">
        <h3>Evidence</h3><div id="evidence" class="number">...</div>
      </div>
      <div class="card">
        <a href="/docs">Buka API Documentation</a>
      </div>
      <script>
        async function load() {
          const [t,f,e] = await Promise.all([
            fetch('/api/targets').then(r=>r.json()),
            fetch('/findings').then(r=>r.json()),
            fetch('/api/evidence').then(r=>r.json())
          ]);
          document.getElementById('targets').textContent=t.length;
          document.getElementById('findings').textContent=f.length;
          document.getElementById('evidence').textContent=e.length;
        }
        load().catch(()=>{});
      </script>
    </body>
    </html>
    """

@app.get("/findings")
def findings():
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM findings ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]

@app.get("/health")
def health():
    return {"status": "healthy"}
