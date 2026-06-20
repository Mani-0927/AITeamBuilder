import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, unique=True, nullable=False)
    full_name = Column(String, nullable=False)
    skills = Column(String, nullable=False)  # Comma-separated or JSON
    bio = Column(String, nullable=True)
    interests = Column(String, nullable=True)  # Comma-separated or JSON
    experience_years = Column(Integer, default=0)
    availability = Column(String, nullable=False, default="Full-time")  # e.g., Full-time, Part-time, Weekends
    github_username = Column(String, nullable=True)
    current_role = Column(String, nullable=True)  # Skill classification e.g. Frontend, Backend, AI/ML, UI/UX, DevOps, Presenter
    strengths = Column(String, nullable=True)  # Markdown or JSON from profile analyzer
    weaknesses = Column(String, nullable=True)  # Markdown or JSON from profile analyzer

    # Relationships
    github_analysis = relationship("GithubAnalysis", back_populates="profile", uselist=False, cascade="all, delete-orphan")
    team_membership = relationship("TeamMember", back_populates="profile", cascade="all, delete-orphan")
    roles = relationship("Role", back_populates="profile", cascade="all, delete-orphan")

class GithubAnalysis(Base):
    __tablename__ = "github_analysis"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), unique=True, nullable=False)
    score = Column(Integer, default=0)
    technologies = Column(String, nullable=True)  # Comma-separated
    public_repos = Column(Integer, default=0)
    stars = Column(Integer, default=0)
    contributions_estimate = Column(Integer, default=0)
    last_analyzed = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    profile = relationship("Profile", back_populates="github_analysis")

class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    explanation = Column(String, nullable=True)  # Detailed markdown explainability report
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    members = relationship("TeamMember", back_populates="team", cascade="all, delete-orphan")
    roles = relationship("Role", back_populates="team", cascade="all, delete-orphan")
    project_recommendations = relationship("ProjectRecommendation", back_populates="team", cascade="all, delete-orphan")
    success_prediction = relationship("SuccessPrediction", back_populates="team", uselist=False, cascade="all, delete-orphan")
    conflict_reports = relationship("ConflictReport", back_populates="team", cascade="all, delete-orphan")

class TeamMember(Base):
    __tablename__ = "team_members"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    profile_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    assigned_role = Column(String, nullable=True)  # Hackathon specific role, e.g. Team Lead

    # Relationships
    team = relationship("Team", back_populates="members")
    profile = relationship("Profile", back_populates="team_membership")

class CompatibilityScore(Base):
    __tablename__ = "compatibility_scores"

    id = Column(Integer, primary_key=True, index=True)
    profile_a_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    profile_b_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    score = Column(Float, nullable=False)  # 0 to 100
    reason = Column(String, nullable=True)

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    profile_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)  # e.g., Team Lead, Backend Developer
    tasks = Column(String, nullable=True)   # Description of tasks

    # Relationships
    team = relationship("Team", back_populates="roles")
    profile = relationship("Profile", back_populates="roles")

class ProjectRecommendation(Base):
    __tablename__ = "project_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    suggested_tech_stack = Column(String, nullable=False)

    # Relationships
    team = relationship("Team", back_populates="project_recommendations")

class SuccessPrediction(Base):
    __tablename__ = "success_predictions"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), unique=True, nullable=False)
    probability = Column(Float, nullable=False)  # Percentage 0 to 100
    rationale = Column(String, nullable=True)

    # Relationships
    team = relationship("Team", back_populates="success_prediction")

class ConflictReport(Base):
    __tablename__ = "conflict_reports"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    severity = Column(String, nullable=False)  # Low, Medium, High
    conflict_type = Column(String, nullable=False)  # Missing Skill, Schedule, Collaboration
    description = Column(String, nullable=False)

    # Relationships
    team = relationship("Team", back_populates="conflict_reports")
