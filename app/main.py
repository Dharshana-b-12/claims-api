import pandas as pd
from fastapi import FastAPI, UploadFile, Depends, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path
from fastapi.responses import FileResponse


from .database import engine, Base, get_db
from .models import Claim
from .services import validate_claims

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Claims Validation API")
# Define the path to the directory containing the static front-end files
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

@app.get("/", include_in_schema=False)
def serve_home():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/claims/upload")
async def upload_claims(file: UploadFile, db: Session = Depends(get_db)):
    df = pd.read_csv(file.file)
    valid, rejected = validate_claims(df)

    valid = valid.astype(object).where(valid.notna(), None)
    for row in valid.to_dict(orient="records"):
        db.merge(Claim(**row))
    db.commit()

    return {
        "accepted": len(valid),
        "rejected": len(rejected),
        "rejected_details": rejected[["claim_id", "error"]].to_dict(orient="records"),
    }


@app.get("/claims")
def list_claims(status: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Claim)
    if status:
        q = q.filter(Claim.status == status)
    return q.all()


@app.get("/reports/denial-summary")
def denial_summary(db: Session = Depends(get_db)):
    df = pd.read_sql(db.query(Claim).statement, db.bind)
    summary = df.groupby("payer").agg(
        total=("claim_id", "count"),
        denied=("status", lambda s: int((s == "Denied").sum())),
    )
    summary["denial_rate_pct"] = (summary["denied"] / summary["total"] * 100).round(1)
    return summary.reset_index().to_dict(orient="records")


@app.put("/claims/{claim_id}/resubmit")
def resubmit(claim_id: str, db: Session = Depends(get_db)):
    claim = db.get(Claim, claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    if claim.status != "Denied":
        raise HTTPException(status_code=400, detail="Only denied claims can be resubmitted")
    claim.status = "Pending"
    claim.denial_reason = None
    db.commit()
    return {"claim_id": claim_id, "new_status": "Pending"}
# Claims Validation API
