from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app import models, schemas, security
from app.database import get_tenant_db

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/", response_model=schemas.DashboardAnalyticsOut)
def get_dashboard_analytics(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    # Total counts
    total_users = db.query(models.User).count()
    total_profiles = db.query(models.Profile).count()
    total_teams = db.query(models.Team).count()

    # Role distribution
    roles = ["Frontend", "Backend", "AI/ML", "UI/UX", "DevOps", "Presenter"]
    role_dist = {r: 0 for r in roles}
    
    db_roles = db.query(
        models.Profile.current_role, 
        func.count(models.Profile.id)
    ).group_by(models.Profile.current_role).all()
    
    for role_name, count in db_roles:
        if role_name in role_dist:
            role_dist[role_name] = count
        elif role_name is not None:
            role_dist[role_name] = count

    # Average GitHub Score
    avg_score_query = db.query(func.avg(models.GithubAnalysis.score)).scalar()
    average_github_score = float(round(avg_score_query, 1)) if avg_score_query is not None else 0.0

    # Recent activities
    recent_activity = []
    
    # Recently joined students
    recent_students = db.query(models.Profile).order_by(models.Profile.id.desc()).limit(3).all()
    for s in recent_students:
        recent_activity.append(f"Student '{s.full_name}' joined the hackathon pool.")
        
    # Recently formed teams
    recent_teams = db.query(models.Team).order_by(models.Team.created_at.desc()).limit(3).all()
    for t in recent_teams:
        recent_activity.append(f"Team '{t.name}' was formed and optimized by the Agentic AI system.")

    # Default activity if database is brand new
    if not recent_activity:
        recent_activity.append("HackMatch AI platform initialized. Ready for registration.")

    return {
        "total_users": total_users,
        "total_profiles": total_profiles,
        "total_teams": total_teams,
        "role_distribution": role_dist,
        "average_github_score": average_github_score,
        "recent_activity": recent_activity
    }
