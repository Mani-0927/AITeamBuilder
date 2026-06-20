from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
import datetime

# --- User & Auth ---
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserLogin(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    created_at: datetime.datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# --- GitHub Analysis ---
class GithubAnalysisOut(BaseModel):
    id: int
    profile_id: int
    score: int
    technologies: Optional[str] = None
    public_repos: int
    stars: int
    contributions_estimate: int
    last_analyzed: datetime.datetime

    class Config:
        from_attributes = True

# --- Profile ---
class ProfileBase(BaseModel):
    full_name: str
    skills: str  # Comma-separated
    bio: Optional[str] = None
    interests: Optional[str] = None  # Comma-separated
    experience_years: int = 0
    availability: str = "Full-time"
    github_username: Optional[str] = None

class ProfileCreate(ProfileBase):
    pass

class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    skills: Optional[str] = None
    bio: Optional[str] = None
    interests: Optional[str] = None
    experience_years: Optional[int] = None
    availability: Optional[str] = None
    github_username: Optional[str] = None

class ProfileOut(ProfileBase):
    id: int
    user_id: int
    current_role: Optional[str] = None
    strengths: Optional[str] = None
    weaknesses: Optional[str] = None
    github_analysis: Optional[GithubAnalysisOut] = None

    class Config:
        from_attributes = True

# --- Team Members ---
class TeamMemberOut(BaseModel):
    id: int
    team_id: int
    profile_id: int
    assigned_role: Optional[str] = None
    profile: ProfileOut

    class Config:
        from_attributes = True

# --- Project Recommendation ---
class ProjectRecommendationOut(BaseModel):
    id: int
    team_id: int
    title: str
    description: str
    suggested_tech_stack: str

    class Config:
        from_attributes = True

# --- Success Prediction ---
class SuccessPredictionOut(BaseModel):
    id: int
    team_id: int
    probability: float
    rationale: Optional[str] = None

    class Config:
        from_attributes = True

# --- Conflict Report ---
class ConflictReportOut(BaseModel):
    id: int
    team_id: int
    severity: str
    conflict_type: str
    description: str

    class Config:
        from_attributes = True

# --- Role ---
class RoleOut(BaseModel):
    id: int
    team_id: int
    profile_id: int
    title: str
    tasks: Optional[str] = None

    class Config:
        from_attributes = True

# --- Team ---
class TeamOut(BaseModel):
    id: int
    name: str
    explanation: Optional[str] = None
    created_at: datetime.datetime
    members: List[TeamMemberOut] = []
    project_recommendations: List[ProjectRecommendationOut] = []
    success_prediction: Optional[SuccessPredictionOut] = None
    conflict_reports: List[ConflictReportOut] = []
    roles: List[RoleOut] = []

    class Config:
        from_attributes = True

# --- Compatibility Score ---
class CompatibilityScoreOut(BaseModel):
    id: int
    profile_a_id: int
    profile_b_id: int
    score: float
    reason: Optional[str] = None

    class Config:
        from_attributes = True

# --- Analytics Response ---
class DashboardAnalyticsOut(BaseModel):
    total_users: int
    total_profiles: int
    total_teams: int
    role_distribution: dict
    average_github_score: float
    recent_activity: List[str]
