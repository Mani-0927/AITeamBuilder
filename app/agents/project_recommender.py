import json
from app.agents.base import call_gemini

class ProjectRecommenderAgent:
    def __init__(self):
        self.name = "Project Recommendation Agent"

    def recommend(self, team_members: list, theme: str | None = None) -> list:
        """
        Recommends 3 suitable project ideas based on team strengths.
        """
        members_summary = []
        all_skills = []
        all_interests = []
        for m in team_members:
            members_summary.append({
                "name": m.full_name,
                "role": m.current_role,
                "skills": m.skills
            })
            all_skills.extend([s.strip() for s in m.skills.split(",")])
            if m.interests:
                all_interests.extend([i.strip() for i in m.interests.split(",")])

        unique_skills = list(set(all_skills))
        unique_interests = list(set(all_interests))

        theme_context = f"\nTarget Hackathon Theme Focus: '{theme}'" if theme else ""

        prompt = f"""
        You are the Hackathon Project Recommendation Agent.{theme_context}
        Based on the team members below, recommend exactly 3 highly suitable and creative hackathon projects.
        {"Make sure all three project suggestions directly address the target theme: " + theme if theme else ""}
        
        Team Members:
        {json.dumps(members_summary, indent=2)}

        Combined Skills: {", ".join(unique_skills)}
        Combined Interests: {", ".join(unique_interests)}

        For each project, define:
        1. A catchy title.
        2. A clear 2-sentence description of the problem solved and the approach.
        3. A suggested technology stack leveraging their skills.

        Return ONLY a JSON list of objects:
        [
            {{
                "title": "EcoRoute Planner",
                "description": "An interactive mapping tool that optimizes delivery routes for electric vehicles to minimize power consumption. It computes carbon savings using real-time terrain data.",
                "suggested_tech_stack": "Python, FastAPI, LeafletJS, Google Maps API, SQLAlchemy"
            }},
            ...
        ]
        """

        system_instruction = "You are a hackathon project advisor. Generate 3 project ideas matching developer skills and return as JSON list."

        gemini_response = call_gemini(prompt, system_instruction=system_instruction, json_mode=True)

        if gemini_response:
            try:
                clean_json = gemini_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                projects = json.loads(clean_json.strip())
                if isinstance(projects, list) and len(projects) > 0:
                    return projects
            except Exception:
                pass # Fallback to local rule-based engine below

        # Rule-based fallback logic
        projects = []
        
        roles_present = [m.current_role for m in team_members]
        has_aiml = "AI/ML" in roles_present
        has_design = "UI/UX" in roles_present
        
        # We will check common interests to customize the recommendations
        interests_lower = [i.lower() for i in unique_interests]
        
        # 1. Project 1
        if has_aiml:
            p1_title = "HackSmart AI Copilot"
            p1_desc = "An agentic AI coding companion that assists hackathon teams in scaffolding project setups and checking API structures in real time. It analyzes team strengths and distributes code tasks automatically."
            p1_tech = "Python, FastAPI, Gemini API, SQLite, React, Bootstrap 5"
        else:
            p1_title = "CollabHub Hackathon Manager"
            p1_desc = "A collaborative workspace designed for rapid prototype design. It lets teams track tasks, share mockups, and sync REST endpoints automatically."
            p1_tech = "FastAPI, PostgreSQL, React, Bootstrap 5, WebSockets"
            
        # 2. Project 2
        if "fintech" in interests_lower or "finance" in interests_lower or "web3" in interests_lower:
            p2_title = "MicroPay: Split Ledger"
            p2_desc = "A mobile-first budgeting platform that splits shared living costs automatically using optical character recognition. It creates clean visual analytics showing spending habits."
            p2_tech = "FastAPI, Tesseract OCR, SQLite, VueJS, Chart.js"
        elif "healthcare" in interests_lower or "health" in interests_lower or "fitness" in interests_lower:
            p2_title = "AeroFit: Indoor Air Quality & Fitness Tracker"
            p2_desc = "A smart fitness tool that cross-references user heart rate statistics with indoor sensor logs. It suggests optimal exercise intervals depending on room carbon levels."
            p2_tech = "FastAPI, SQLite, React Native, Chart.js, IoT WebSockets"
        else:
            p2_title = "EduQuest: Gamified Coding Platform"
            p2_desc = "An interactive portal where students learn programming concepts by completing game quests. It features an automated code evaluation sandbox."
            p2_tech = "Python, FastAPI, Docker Sandboxing, TailwindCSS, VueJS"

        # 3. Project 3
        if "environment" in interests_lower or "green" in interests_lower or "climate" in interests_lower:
            p3_title = "CarbonTrace IoT Dashboard"
            p3_desc = "A real-time carbon emissions tracking system that connects to building meters. It highlights energy waste zones using a beautiful glassmorphic visualization map."
            p3_tech = "FastAPI, SQLite, LeafletJS, ChartJS, Python scripting"
        else:
            p3_title = "TaskFlow: Kanban for Developers"
            p3_desc = "A dynamic task board featuring keyboard-shortcuts and real-time multiplayer updates. It includes a built-in Pomodoro timer to maximize developer productivity."
            p3_tech = "FastAPI, SQLite, HTML5 Drag-and-Drop API, Vanilla JS, Bootstrap 5"

        if theme:
            p1_title = f"[{theme}] {p1_title}"
            p2_title = f"[{theme}] {p2_title}"
            p3_title = f"[{theme}] {p3_title}"
            p1_desc = f"Designed specifically for the '{theme}' track. {p1_desc}"
            p2_desc = f"Custom tailored to support the '{theme}' hackathon scope. {p2_desc}"
            p3_desc = f"Optimized to target key technology needs in the '{theme}' space. {p3_desc}"

        projects.append({"title": p1_title, "description": p1_desc, "suggested_tech_stack": p1_tech})
        projects.append({"title": p2_title, "description": p2_desc, "suggested_tech_stack": p2_tech})
        projects.append({"title": p3_title, "description": p3_desc, "suggested_tech_stack": p3_tech})

        return projects
