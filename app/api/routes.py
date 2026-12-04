from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from app.core.database import connect

router = APIRouter()

SEVERITIES = {
    "Informational", "Low", "Medium", "High", "Critical"
}

class TargetInput(BaseModel):
    url: HttpUrl
    authorized: bool = False

class FindingInput(BaseModel):
    target_id: int
    title: str
    severity: str
    description: str = ""

@router.post("/targets")
def add_target(data: TargetInput):
    url = str(data.url)

    with connect() as db:
        cur = db.execute(
            "INSERT INTO targets (url, authorized) VALUES (?, ?)",
            (url, int(data.authorized))
        )
        db.execute(
            "INSERT INTO audit_logs (action, details) VALUES (?, ?)",
            ("ADD_TARGET", url)
        )
        return {"id": cur.lastrowid, "url": url,
                "authorized": data.authorized}

@router.get("/targets")
def list_targets():
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM targets ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]

@router.post("/findings")
def add_finding(data: FindingInput):
    if data.severity not in SEVERITIES:
        raise HTTPException(400, "Invalid severity")

    with connect() as db:
        target = db.execute(
            "SELECT id FROM targets WHERE id = ? AND authorized = 1",
            (data.target_id,)
        ).fetchone()

        if not target:
            raise HTTPException(
                403, "Target tidak ditemukan atau belum diotorisasi"
            )

        cur = db.execute(
            """INSERT INTO findings
            (target_id, title, severity, description)
            VALUES (?, ?, ?, ?)""",
            (data.target_id, data.title,
             data.severity, data.description)
        )
        db.execute(
            "INSERT INTO audit_logs (action, details) VALUES (?, ?)",
            ("ADD_FINDING", data.title)
        )
        return {"id": cur.lastrowid, "status": "saved"}
