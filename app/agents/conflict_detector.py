import json
from app.agents.base import call_gemini

class ConflictDetectorAgent:
    def __init__(self):
        self.name = "Conflict Detection Agent"

    def detect(self, team_members: list, compatibility_scores: list) -> list:
        """
        Scans a team for potential structural, skill, or schedule conflicts.
        Returns:
            list of dicts: [
                {"severity": str, "conflict_type": str, "description": str},
                ...
            ]
        """
        members_summary = []
        for m in team_members:
            members_summary.append({
                "name": m.full_name,
                "role": m.current_role,
                "experience": f"{m.experience_years} years",
                "availability": m.availability
            })

        prompt = f"""
        You are the Hackathon Conflict Detection Agent.
        Scan the following team members for any collaborative, scheduling, or technical risks:
        
        Team Members:
        {json.dumps(members_summary, indent=2)}

        Identify:
        1. Missing critical skills (e.g. no Frontend Developer, no UI/UX, or no Backend Developer).
        2. Schedule/Availability clashes (e.g., mixing Full-time with Weekends-only or Part-time, causing potential meeting bottlenecks).
        3. Extreme skill/experience imbalances (e.g. all members are juniors with < 1 year experience, or excessive duplicate roles causing redundancy).

        Return ONLY a JSON list of objects:
        [
            {{
                "severity": "Medium",
                "conflict_type": "Missing Skill",
                "description": "The team lacks a dedicated UI/UX Designer, which might result in a poorly styled dashboard prototype."
            }}
        ]
        If no conflicts are found, return an empty list: []
        """

        system_instruction = "You are a risk analyzer agent. Scan team profiles and output a JSON array of conflict objects or empty list."

        gemini_response = call_gemini(prompt, system_instruction=system_instruction, json_mode=True)

        if gemini_response:
            try:
                clean_json = gemini_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                conflicts = json.loads(clean_json.strip())
                if isinstance(conflicts, list):
                    return conflicts
            except Exception:
                pass # Fallback to local rule-based engine below

        # Rule-based fallback logic
        conflicts = []
        
        roles_present = [m.current_role for m in team_members]
        availabilities = [m.availability for m in team_members]
        experiences = [m.experience_years for m in team_members]

        # 1. Check Missing Skills
        if "Frontend" not in roles_present and "UI/UX" not in roles_present:
            conflicts.append({
                "severity": "High",
                "conflict_type": "Missing Skill",
                "description": "No dedicated Frontend or UI/UX specialist. Building visual prototype screens will require team members to work outside their primary domains."
            })
        
        if "Backend" not in roles_present:
            conflicts.append({
                "severity": "High",
                "conflict_type": "Missing Skill",
                "description": "Lacks a Backend developer to build server logic, database connections, and FastAPI API routes."
            })
            
        if "Presenter" not in roles_present:
            conflicts.append({
                "severity": "Low",
                "conflict_type": "Missing Skill",
                "description": "No dedicated Product Presenter. The team must allocate time for developers to practice pitching their prototype."
            })

        # 2. Check Schedule Conflicts
        unique_avail = set(availabilities)
        if len(unique_avail) > 1:
            if "Weekends" in unique_avail and "Full-time" in unique_avail:
                conflicts.append({
                    "severity": "Medium",
                    "conflict_type": "Schedule",
                    "description": f"Conflicting schedules detected: Some members work Full-time while others are limited to Weekends. Coordinating sync-up times will be challenging."
                })
            elif "Part-time" in unique_avail and "Full-time" in unique_avail:
                conflicts.append({
                    "severity": "Low",
                    "conflict_type": "Schedule",
                    "description": "Partial availability overlap. Establish clear documentation to support asynchronous work handoffs."
                })

        # 3. Check Experience / Structure imbalance
        avg_exp = sum(experiences) / len(experiences) if experiences else 0
        if avg_exp < 1.0:
            conflicts.append({
                "severity": "High",
                "conflict_type": "Collaboration",
                "description": "Low average experience level. The team has no senior or mid-level developer to resolve complex bugs or architectural blocks."
            })
            
        # 4. Check Redundancy
        for role in set(roles_present):
            count = roles_present.count(role)
            if count >= 3:
                conflicts.append({
                    "severity": "Low",
                    "conflict_type": "Collaboration",
                    "description": f"High redundancy of {role} developers ({count} members). Task distributions should be planned carefully to prevent duplicate efforts."
                })

        return conflicts
