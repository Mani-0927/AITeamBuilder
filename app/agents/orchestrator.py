import logging
import random
from sqlalchemy.orm import Session
from app import models

# Import individual agents
from app.agents.github_analyzer import GithubAnalyzerAgent
from app.agents.profile_analyzer import ProfileAnalyzerAgent
from app.agents.skill_classifier import SkillClassifierAgent
from app.agents.compatibility_agent import CompatibilityAgent
from app.agents.team_formation import TeamFormationAgent
from app.agents.role_assignment import RoleAssignmentAgent
from app.agents.success_predictor import SuccessPredictorAgent
from app.agents.conflict_detector import ConflictDetectorAgent
from app.agents.project_recommender import ProjectRecommenderAgent
from app.agents.explainability import ExplainabilityAgent

logger = logging.getLogger("hackmatch.agents.orchestrator")

class AgentOrchestrator:
    def __init__(self):
        self.github_agent = GithubAnalyzerAgent()
        self.profile_agent = ProfileAnalyzerAgent()
        self.classifier_agent = SkillClassifierAgent()
        self.compatibility_agent = CompatibilityAgent()
        self.formation_agent = TeamFormationAgent()
        self.role_agent = RoleAssignmentAgent()
        self.success_agent = SuccessPredictorAgent()
        self.conflict_agent = ConflictDetectorAgent()
        self.project_agent = ProjectRecommenderAgent()
        self.explain_agent = ExplainabilityAgent()

    def run_orchestration(self, db: Session, team_size: int = 3, theme: str | None = None, log_callback=None) -> list:
        """
        Orchestrates the multi-agent pipeline:
        1. Analyzes Profiles & GitHub for all students.
        2. Computes Compatibility Matrix.
        3. Forms balanced teams.
        4. Assigns roles, predicts success, checks conflicts, recommends projects.
        5. Explains decisions.
        6. Persists details to DB.
        """
        def send_log(msg: str):
            logger.info(msg)
            if log_callback:
                log_callback(msg)

        send_log("🚀 Starting HackMatch AI Multi-Agent Orchestration Pipeline...")
        if theme:
            send_log(f"🎯 Target Hackathon Theme Focus: '{theme}'")

        # 1. Fetch all students
        profiles = db.query(models.Profile).all()
        if len(profiles) < 2:
            send_log("⚠️ Error: At least 2 profiles are required to form teams.")
            raise ValueError("Need at least 2 profiles to form teams.")

        send_log(f"📋 Found {len(profiles)} registered developer profiles. Beginning individual analyses...")

        # 2. individual analysis (GitHub, Profile, Classification)
        for idx, profile in enumerate(profiles):
            send_log(f"👤 [{idx+1}/{len(profiles)}] Analyzing student: {profile.full_name}...")
            
            # GitHub analyzer
            git_analysis = db.query(models.GithubAnalysis).filter(models.GithubAnalysis.profile_id == profile.id).first()
            if not git_analysis:
                send_log(f"  🔍 [GitHub Analyzer Agent] Syncing repository data for username: '{profile.github_username or 'none'}'...")
                res = self.github_agent.analyze(profile.github_username, profile.skills)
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
                db.refresh(profile)
                send_log(f"  ✅ [GitHub Analyzer Agent] Completed. Score: {res['score']}/100. Technologies: {res['technologies']}")
            
            # Profile & Skill Classification analyzer
            if not profile.current_role or not profile.strengths or not profile.weaknesses:
                send_log(f"  🔍 [Profile Analyzer Agent] Analyzing skills, bio, and experience parameters...")
                github_dict = {
                    "score": git_analysis.score,
                    "technologies": git_analysis.technologies
                }
                profile_dict = {
                    "skills": profile.skills,
                    "bio": profile.bio,
                    "interests": profile.interests,
                    "experience_years": profile.experience_years,
                    "availability": profile.availability
                }
                prof_res = self.profile_agent.analyze(profile_dict, github_dict)
                
                send_log(f"  🔍 [Skill Classification Agent] Mapping student to primary hackathon domain...")
                class_res = self.classifier_agent.classify(profile.skills, prof_res["suggested_role"])
                
                profile.strengths = prof_res["strengths"]
                profile.weaknesses = prof_res["weaknesses"]
                profile.current_role = class_res["classification"]
                db.commit()
                db.refresh(profile)
                send_log(f"  ✅ [Skill Classification Agent] Classifed as: '{profile.current_role}'")

        send_log("👥 All user profiles analyzed and classified. Calculating pairwise compatibility scores...")

        # 3. Pairwise compatibility scores
        profiles = db.query(models.Profile).all() # Refresh profiles list
        for i in range(len(profiles)):
            for j in range(i + 1, len(profiles)):
                p_a = profiles[i]
                p_b = profiles[j]
                
                # Check if score exists
                score_obj = db.query(models.CompatibilityScore).filter(
                    ((models.CompatibilityScore.profile_a_id == p_a.id) & (models.CompatibilityScore.profile_b_id == p_b.id)) |
                    ((models.CompatibilityScore.profile_a_id == p_b.id) & (models.CompatibilityScore.profile_b_id == p_a.id))
                ).first()

                if not score_obj:
                    # Calculate compatibility
                    dict_a = {"full_name": p_a.full_name, "skills": p_a.skills, "current_role": p_a.current_role, "experience_years": p_a.experience_years, "interests": p_a.interests, "availability": p_a.availability}
                    dict_b = {"full_name": p_b.full_name, "skills": p_b.skills, "current_role": p_b.current_role, "experience_years": p_b.experience_years, "interests": p_b.interests, "availability": p_b.availability}
                    
                    comp_res = self.compatibility_agent.calculate(dict_a, dict_b, theme=theme)
                    
                    score_obj = models.CompatibilityScore(
                        profile_a_id=p_a.id,
                        profile_b_id=p_b.id,
                        score=comp_res["score"],
                        reason=comp_res["reason"]
                    )
                    db.add(score_obj)
        db.commit()
        send_log("✅ Pairwise compatibility matrix updated.")

        # 4. Clear old teams and all child tables explicitly to prevent orphaned SQLite records
        send_log("🗑️ Clearing old teams and member relationships to perform a global optimization...")
        db.query(models.TeamMember).delete()
        db.query(models.Role).delete()
        db.query(models.SuccessPrediction).delete()
        db.query(models.ConflictReport).delete()
        db.query(models.ProjectRecommendation).delete()
        db.query(models.Team).delete()
        db.commit()

        # 5. Form teams
        send_log("⚡ [Team Formation Agent] Invoking team clustering algorithm...")
        all_compat = db.query(models.CompatibilityScore).all()
        formed_teams = self.formation_agent.form_teams(profiles, all_compat, team_size=team_size, theme=theme)
        send_log(f"🎉 [Team Formation Agent] Formed {len(formed_teams)} teams successfully.")

        # 6. Analyze and enrich each formed team
        creative_names = [
            "DevDynasty", "CodeCrafters", "ByteBusters", "Algorhythms", 
            "SyntaxSorcerers", "NeuralKnights", "PromptPioneers", 
            "DataDruids", "StackSlayers", "GitGurus"
        ]
        random.shuffle(creative_names)

        final_teams = []
        for idx, member_list in enumerate(formed_teams):
            team_name = creative_names[idx % len(creative_names)] + f" {random.randint(10, 99)}"
            send_log(f"📦 [Orchestrator] Processing Team '{team_name}' ({len(member_list)} members)...")

            # Create team record
            team_obj = models.Team(name=team_name)
            db.add(team_obj)
            db.commit()
            db.refresh(team_obj)

            # Create members
            for m in member_list:
                tm = models.TeamMember(team_id=team_obj.id, profile_id=m.id)
                db.add(tm)
            db.commit()

            # Role assignment
            send_log(f"  🔍 [Role Assignment Agent] Allocating titles and tasks...")
            roles_assigned = self.role_agent.assign_roles(member_list)
            for role_info in roles_assigned:
                # Update TeamMember role
                tm_record = db.query(models.TeamMember).filter(
                    models.TeamMember.team_id == team_obj.id,
                    models.TeamMember.profile_id == role_info["profile_id"]
                ).first()
                if tm_record:
                    tm_record.assigned_role = role_info["title"]
                
                # Add to Role model
                role_obj = models.Role(
                    team_id=team_obj.id,
                    profile_id=role_info["profile_id"],
                    title=role_info["title"],
                    tasks=role_info["tasks"]
                )
                db.add(role_obj)
            db.commit()

            # Success prediction
            send_log(f"  🔍 [Success Prediction Agent] Estimating prototype delivery rating...")
            success_res = self.success_agent.predict(member_list, roles_assigned, all_compat)
            success_obj = models.SuccessPrediction(
                team_id=team_obj.id,
                probability=success_res["probability"],
                rationale=success_res["rationale"]
            )
            db.add(success_obj)

            # Conflict detection
            send_log(f"  🔍 [Conflict Detection Agent] Evaluating schedule and skills risks...")
            conflicts_res = self.conflict_agent.detect(member_list, all_compat)
            for c in conflicts_res:
                c_obj = models.ConflictReport(
                    team_id=team_obj.id,
                    severity=c["severity"],
                    conflict_type=c["conflict_type"],
                    description=c["description"]
                )
                db.add(c_obj)

            # Project recommendations
            send_log(f"  🔍 [Project Recommendation Agent] Suggesting custom hackathon scopes...")
            projects_res = self.project_agent.recommend(member_list, theme=theme)
            for p in projects_res:
                p_obj = models.ProjectRecommendation(
                    team_id=team_obj.id,
                    title=p["title"],
                    description=p["description"],
                    suggested_tech_stack=p["suggested_tech_stack"]
                )
                db.add(p_obj)
            db.commit()

            # Explainability
            send_log(f"  🔍 [Explainability Agent] Compiling final decision rationale report...")
            explanation_report = self.explain_agent.explain(
                team_name=team_name,
                members=member_list,
                roles=roles_assigned,
                success=success_res,
                conflicts=conflicts_res,
                projects=projects_res,
                theme=theme
            )
            team_obj.explanation = explanation_report
            db.commit()
            
            db.refresh(team_obj)
            final_teams.append(team_obj)
            send_log(f"  ✅ Team '{team_name}' fully structured and explained.")

        send_log("🏁 HackMatch AI Team Generation completed successfully!")
        return final_teams
orchestrator = AgentOrchestrator()
