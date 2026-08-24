"""Health endpoints"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database.session import get_db

router = APIRouter(tags=["Health"])


@router.get("/health/detailed")
def detailed_health_check(db: Session = Depends(get_db)):
    """Detailed health check with database status"""
    health_status = {"status": "ok", "components": {}}
    
    try:
        db.execute(text("SELECT 1"))
        health_status["components"]["database"] = {"status": "ok"}
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["components"]["database"] = {"status": "error", "message": str(e)}
    
    return health_status
