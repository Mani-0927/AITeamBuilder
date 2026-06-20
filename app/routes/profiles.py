from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import datetime

from app import models, schemas, security
from app.database import get_tenant_db
from app.agents.github_analyzer import GithubAnalyzerAgent
from app.agents.profile_analyzer import ProfileAnalyzerAgent
from app.agents.skill_classifier import SkillClassifierAgent

router = APIRouter(prefix="/profiles", tags=["Profiles"])

@router.get("/me", response_model=schemas.ProfileOut)
def get_my_profile(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found."
        )
    return profile

@router.put("/me", response_model=schemas.ProfileOut)
def update_my_profile(
    profile_in: schemas.ProfileUpdate,
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found."
        )

    # Update fields
    update_data = profile_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)
    
    # If skills, bio or github_username changes, we reset the role & analysis fields 
    # to force agents to re-analyze during team generation.
    if "skills" in update_data or "bio" in update_data or "github_username" in update_data:
        profile.current_role = None
        profile.strengths = None
        profile.weaknesses = None
        # Delete old Github Analysis so it regenerates
        if profile.github_analysis:
            db.delete(profile.github_analysis)

    db.commit()
    db.refresh(profile)
    return profile

@router.post("/me/analyze-github", response_model=schemas.GithubAnalysisOut)
def trigger_github_analysis(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_tenant_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found."
        )

    github_agent = GithubAnalyzerAgent()
    profile_agent = ProfileAnalyzerAgent()
    classifier_agent = SkillClassifierAgent()
    
    # Run GitHub analyzer
    res = github_agent.analyze(profile.github_username, profile.skills)
    
    # Update or create GithubAnalysis record
    git_analysis = db.query(models.GithubAnalysis).filter(models.GithubAnalysis.profile_id == profile.id).first()
    if git_analysis:
        git_analysis.score = res["score"]
        git_analysis.technologies = res["technologies"]
        git_analysis.public_repos = res["public_repos"]
        git_analysis.stars = res["stars"]
        git_analysis.contributions_estimate = res["contributions_estimate"]
        git_analysis.last_analyzed = datetime.datetime.utcnow()
    else:
        git_analysis = models.GithubAnalysis(
            profile_id=profile.id,
            score=res["score"],
            technologies=res["technologies"],
            public_repos=res["public_repos"],
            stars=res["stars"],
            contributions_estimate=res["contributions_estimate"]
        )
        db.add(git_analysis)
        
    db.commit()
    db.refresh(git_analysis)
    
    # Also update profile roles and strengths immediately while we have it
    github_dict = {"score": git_analysis.score, "technologies": git_analysis.technologies}
    profile_dict = {
        "skills": profile.skills,
        "bio": profile.bio,
        "interests": profile.interests,
        "experience_years": profile.experience_years,
        "availability": profile.availability
    }
    prof_res = profile_agent.analyze(profile_dict, github_dict)
    class_res = classifier_agent.classify(profile.skills, prof_res["suggested_role"])
    
    profile.strengths = prof_res["strengths"]
    profile.weaknesses = prof_res["weaknesses"]
    profile.current_role = class_res["classification"]
    db.commit()
    
    return git_analysis
