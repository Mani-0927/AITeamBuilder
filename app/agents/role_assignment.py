import json
from app.agents.base import call_gemini

class RoleAssignmentAgent:
    def __init__(self):
        self.name = "Role Assignment Agent"

    def assign_roles(self, team_members: list) -> list:
        """
        Assigns roles and tasks to team members.
        Input:
            team_members: list of dicts/objects representing student profiles
        Returns:
            list of dicts: [
                {"profile_id": int, "title": str, "tasks": str},
                ...
            ]
        """
        # Convert to dictionary representation for prompting and fallback logic
        members_data = []
        for m in team_members:
            members_data.append({
                "id": m.id,
                "full_name": m.full_name,
                "skills": m.skills,
                "current_role": m.current_role or "Backend",
                "experience_years": m.experience_years
            })

        members_json = json.dumps(members_data, indent=2)

        prompt = f"""
        You are the Hackathon Role Assignment Agent.
        Assign a specific hackathon project role and a brief list of tasks to each member of this team:
        
        Team Members:
        {members_json}

        Allowed Roles:
        - Team Lead & Backend Developer
        - Backend Engineer
        - Frontend Lead
        - UI/UX Designer & Frontend Developer
        - AI/ML Lead
        - DevOps Specialist
        - Product Manager & Presenter

        Assign exactly one unique role to each student. The student with the most experience or strong leadership/presenter qualities is usually the best candidate for Team Lead.

        Return ONLY a JSON list of objects:
        [
            {{
                "profile_id": 1,
                "title": "Team Lead & Backend Developer",
                "tasks": "Coordinate team sprints, set up database schemas, and manage FastAPI routing."
            }},
            ...
        ]
        """

        system_instruction = "You are a role assigner agent for hackathon teams. Return JSON listing profile_id, title, and tasks for each member."

        gemini_response = call_gemini(prompt, system_instruction=system_instruction, json_mode=True)

        if gemini_response:
            try:
                clean_json = gemini_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                assignments = json.loads(clean_json.strip())
                
                # Double-check formats
                if isinstance(assignments, list) and len(assignments) == len(team_members):
                    return assignments
            except Exception:
                pass # Fallback to local rule-based engine below

        # Rule-based fallback logic
        assignments = []
        
        # Sort members by experience descending to pick a Team Lead candidate
        sorted_members = sorted(members_data, key=lambda x: x["experience_years"], reverse=True)
        lead_id = sorted_members[0]["id"] if sorted_members else None

        role_counter = {}
        for m in members_data:
            m_id = m["id"]
            domain = m["current_role"]
            
            title = ""
            tasks = ""
            
            # Determine title & tasks based on classification and experience
            if m_id == lead_id:
                if domain == "Backend" or domain == "DevOps":
                    title = "Team Lead & Backend Developer"
                    tasks = "Oversee architecture integration, set up backend API infrastructure, database modeling, and manage project milestone delivery."
                elif domain == "AI/ML":
                    title = "Team Lead & AI Specialist"
                    tasks = "Coordinate task assignments, design AI orchestration pipelines, manage Gemini API prompting, and supervise coding standards."
                elif domain == "Frontend" or domain == "UI/UX":
                    title = "Team Lead & Frontend Architect"
                    tasks = "Lead UI system design, define react state flows, align team schedule, and integrate frontend screens with backend APIs."
                else:
                    title = "Team Lead & Presenter"
                    tasks = "Manage repository structures, define product pitch deck, align project goals, and deliver final hackathon demonstrations."
            else:
                if domain == "Backend":
                    title = "Backend Engineer"
                    tasks = "Build REST APIs, design database schema operations, write unit tests, and deploy background worker queues."
                elif domain == "Frontend":
                    title = "Frontend Developer"
                    tasks = "Implement responsive HTML/CSS structures, design interactive JS handlers, and integrate API endpoints."
                elif domain == "AI/ML":
                    title = "AI/ML Lead"
                    tasks = "Build prompt templates, execute text embedding models, parse data outputs, and build semantic search utilities."
                elif domain == "UI/UX":
                    title = "UI/UX Designer & Stylist"
                    tasks = "Construct interface mockups in Figma, design clean CSS tokens, ensure visual accessibility, and style frontend layout templates."
                elif domain == "DevOps":
                    title = "DevOps & Infrastructure Lead"
                    tasks = "Configure Docker containers, manage GitHub Action pipelines, orchestrate deployments, and monitor logs."
                elif domain == "Presenter":
                    title = "Product Presenter & Pitch Lead"
                    tasks = "Design project slides, outline user personas, conduct feature quality assurance testing, and pitch the hackathon project to judges."
                else:
                    title = "Full-Stack Developer"
                    tasks = "Provide cross-functional development support for database queries, API routing, and web UI layout formatting."

            # Ensure uniqueness check
            if title in role_counter:
                role_counter[title] += 1
                title = f"Associate {title}"
            else:
                role_counter[title] = 1

            assignments.append({
                "profile_id": m_id,
                "title": title,
                "tasks": tasks
            })

        return assignments
