from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.core.database import connect

router = APIRouter()
EVIDENCE_DIR = Path("evidence")
MAX_SIZE = 5 * 1024 * 1024

@router.post("/evidence")
async def upload_evidence(
    target_id: int = Form(...),
    file: UploadFile = File(...)
):
    with connect() as db:
        target = db.execute(
            "SELECT id FROM targets WHERE id=? AND authorized=1",
            (target_id,)
        ).fetchone()

    if not target:
        raise HTTPException(403, "Target belum diotorisasi")

    content = await file.read(MAX_SIZE + 1)
    if len(content) > MAX_SIZE:
        raise HTTPException(413, "Ukuran maksimal 5 MB")

    if not content:
        raise HTTPException(400, "File kosong")

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    suffix = Path(file.filename or "").suffix[:10]
    stored_name = f"{uuid4().hex}{suffix}"
    stored_path = EVIDENCE_DIR / stored_name
    stored_path.write_bytes(content)

    with connect() as db:
        cur = db.execute(
            """INSERT INTO evidence
            (target_id, filename, stored_path)
            VALUES (?, ?, ?)""",
            (target_id, file.filename or "evidence", str(stored_path))
        )
        db.execute(
            "INSERT INTO audit_logs (action, details) VALUES (?, ?)",
            ("UPLOAD_EVIDENCE", stored_name)
        )

    return {"id": cur.lastrowid, "status": "saved"}

@router.get("/evidence")
def list_evidence():
    with connect() as db:
        rows = db.execute(
            """SELECT id, target_id, filename, created_at
            FROM evidence ORDER BY id DESC"""
        ).fetchall()
    return [dict(row) for row in rows]
