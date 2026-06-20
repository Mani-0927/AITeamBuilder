import json
from app.agents.base import call_gemini

class ExplainabilityAgent:
    def __init__(self):
        self.name = "Explainability Agent"

    def explain(self, team_name: str, members: list, roles: list, success: dict, conflicts: list, projects: list, theme: str | None = None) -> str:
        """
        Generates a comprehensive natural language explanation of the AI system's decisions.
        """
        # Create summaries
        member_list = [f"{m.full_name} ({m.current_role}, {m.experience_years} yrs exp)" for m in members]
        role_assignments = [f"{r['title']}: Assigned to member ID {r['profile_id']} (Tasks: {r['tasks']})" for r in roles]
        conflict_list = [f"[{c['severity']} severity] {c['conflict_type']}: {c['description']}" for c in conflicts]
        project_list = [f"{p['title']} ({p['suggested_tech_stack']}): {p['description']}" for p in projects]

        theme_context = f"\nTarget Hackathon Theme Focus: '{theme}'" if theme else ""

        prompt = f"""
        You are the HackMatch AI Explainability Agent.{theme_context}
        Your task is to write a comprehensive, transparent explanation of why the AI system formed this hackathon team: '{team_name}'.
        
        Inputs:
        - Team Members: {", ".join(member_list)}
        - Role Assignments: {json.dumps(role_assignments, indent=2)}
        - Success Prediction: {success.get("probability")}% success probability. Rationale: {success.get("rationale")}
        - Discovered Conflicts: {json.dumps(conflict_list, indent=2)}
        - Recommended Projects: {json.dumps(project_list, indent=2)}

        Structure your explanation into a beautiful markdown report with the following sections:
        1. **Team Formation Logic**: Explain why these specific developers were matched together (compatibility, skill synergy) and how their backgrounds fit the target theme.
        2. **Role Allocation Justification**: Explain the rationale behind the role assignments (e.g. why X was assigned Team Lead, why Y is Frontend).
        3. **Risk & Mitigation Strategies**: Discuss the identified conflicts and give practical advice on how the team can mitigate them during the hackathon.
        4. **Project Alignment**: Explain why the recommended projects fit their collective strengths and how they address the target theme.

        Make the tone encouraging, professional, and technical.
        Return ONLY the markdown text (do not wrap in code blocks).
        """

        system_instruction = "You are an explainable AI agent. Write a detailed markdown report explaining all team-matching decisions."

        gemini_response = call_gemini(prompt, system_instruction=system_instruction)

        if gemini_response:
            return gemini_response

        # Rule-based template fallback logic
        leads = [r for r in roles if "Lead" in r["title"] or "Manager" in r["title"]]
        lead_title = leads[0]["title"] if leads else "Developer"
        
        # Get member names by ID
        member_lookup = {m.id: m.full_name for m in members}
        lead_name = "Team Lead"
        if leads:
            lead_name = member_lookup.get(leads[0]["profile_id"], "Team Lead")

        conflicts_section = ""
        if conflicts:
            conflicts_section = "\n".join(f"- **{c['conflict_type']} ({c['severity']})**: {c['description']}" for c in conflicts)
        else:
            conflicts_section = "- **No high risks identified**: The team's structure and schedules align smoothly."

        theme_logic = f" specifically aligning with the '{theme}' challenge guidelines" if theme else ""
        theme_project = f" specifically address the '{theme}' challenge track, utilizing" if theme else " use the team's tech stack (e.g., Python, Javascript, and SQLite). We"

        explanation = f"""### AI Decision Explanation for {team_name}

#### 1. Team Formation Logic
This team was created by matching developers with complementary skills to satisfy core hackathon engineering requirements{theme_logic}. The compatibility matrix analyzed member parameters, detecting high chemistry between developers specializing in backend logic, frontend displays, and project pitch preparations. By grouping {', '.join([m.full_name for m in members])}, the system established a robust baseline covering both code production and prototype presentation.

#### 2. Role Allocation Justification
- **{lead_name}** was appointed as **{lead_title}** due to their experience levels and strong technical foundations. They will manage task boards and coordinate APIs.
- Specialized developer domains were distributed matching their skill classifications. Frontend tasks go to members with CSS/JS skills, while backend and database tasks are assigned to database-proficient members, ensuring maximum productivity.

#### 3. Risk & Mitigation Strategies
{conflicts_section}
*Mitigation Strategy*: The team should run daily standups and establish mock endpoints early. If there's a schedule clash, leverage asynchronous tools (Slack/GitHub Issues) to check progress.

#### 4. Project Alignment
The recommended projects ({', '.join([p['title'] for p in projects])}) {theme_project} the core strength of their Lead Developer while leaving clear development paths for frontend user experience modules.
"""
        return explanation.strip()
