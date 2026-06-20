import queue
import threading
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List

from app import models, schemas, security
from app.database import get_tenant_db
from app.agents.orchestrator import orchestrator

router = APIRouter(prefix="/teams", tags=["Teams"])

@router.get("/", response_model=List[schemas.TeamOut])
def get_all_teams(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    teams = db.query(models.Team).all()
    return teams

@router.get("/my-team", response_model=schemas.TeamOut)
def get_user_team(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found."
        )
    
    # Find team membership
    membership = db.query(models.TeamMember).filter(models.TeamMember.profile_id == profile.id).first()
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You have not been assigned to a team yet. Generate teams to establish groups!"
        )
        
    team = db.query(models.Team).filter(models.Team.id == membership.team_id).first()
    return team

@router.post("/generate", response_model=List[schemas.TeamOut])
def generate_teams(
    team_size: int = 3,
    theme: str | None = None,
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    """
    Synchronously triggers the agentic team formation.
    """
    try:
        teams = orchestrator.run_orchestration(db, team_size=team_size, theme=theme)
        return teams
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Team generation failed: {str(e)}"
        )

@router.get("/generate-stream")
def generate_teams_stream(
    team_size: int = 3,
    theme: str | None = None,
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    """
    Server-Sent Events (SSE) stream yielding real-time agent execution logs.
    """
    log_queue = queue.Queue()

    def run_pipeline():
        try:
            orchestrator.run_orchestration(db, team_size=team_size, theme=theme, log_callback=log_queue.put)
        except Exception as e:
            log_queue.put(f"❌ Error occurred: {str(e)}")
        finally:
            log_queue.put(None)  # Sentinel to close connection

    # Start the orchestrator in a background thread
    threading.Thread(target=run_pipeline).start()

    def event_generator():
        while True:
            log_msg = log_queue.get()
            if log_msg is None:
                yield "data: [DONE]\n\n"
                break
            yield f"data: {log_msg}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.post("/clear", status_code=status.HTTP_200_OK)
def clear_all_teams(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    """
    Deletes all generated teams and child dependencies from the database.
    """
    try:
        db.query(models.TeamMember).delete()
        db.query(models.Role).delete()
        db.query(models.SuccessPrediction).delete()
        db.query(models.ConflictReport).delete()
        db.query(models.ProjectRecommendation).delete()
        db.query(models.Team).delete()
        db.commit()
        return {"detail": "All teams cleared successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear teams: {str(e)}"
        )
