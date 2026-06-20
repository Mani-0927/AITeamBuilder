import json
from app.agents.base import call_gemini

class SkillClassifierAgent:
    def __init__(self):
        self.name = "Skill Classification Agent"
        self.allowed_roles = ["Frontend", "Backend", "AI/ML", "UI/UX", "DevOps", "Presenter"]

    def classify(self, user_skills: str, suggested_role: str) -> dict:
        """
        Classifies a user into one of: Frontend, Backend, AI/ML, UI/UX, DevOps, Presenter.
        Returns:
            {
                "classification": str
            }
        """
        prompt = f"""
        You are a Hackathon Skill Classification Agent.
        Your task is to classify a developer into exactly one of these six primary domains:
        - Frontend
        - Backend
        - AI/ML
        - UI/UX
        - DevOps
        - Presenter

        Input Profile Data:
        - Skills: {user_skills}
        - Suggested Role from Profile Analyzer: {suggested_role}

        Choose the single best matching classification from the six allowed values. Do not invent new classifications.

        Return ONLY a JSON object:
        {{
            "classification": "Backend"
        }}
        """

        system_instruction = "You are a classification agent that assigns a developer to one of six exact domains. Respond only with JSON."
        
        gemini_response = call_gemini(prompt, system_instruction=system_instruction, json_mode=True)

        if gemini_response:
            try:
                clean_json = gemini_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                data = json.loads(clean_json.strip())
                val = data.get("classification")
                if val in self.allowed_roles:
                    return data
            except Exception:
                pass # Fallback to local rule-based engine below

        # Rule-based fallback logic
        skills_l = user_skills.lower()
        role_l = suggested_role.lower()

        # Order of checks matters for precedence
        if "ml" in skills_l or "ai" in skills_l or "machine learning" in skills_l or "data science" in skills_l or "neural" in skills_l or "ai" in role_l:
            classification = "AI/ML"
        elif "figma" in skills_l or "design" in skills_l or "ui/ux" in skills_l or "adobe" in skills_l or "ux" in role_l:
            classification = "UI/UX"
        elif "react" in skills_l or "vue" in skills_l or "frontend" in skills_l or "css" in skills_l or "html" in skills_l or "angular" in skills_l or "frontend" in role_l:
            classification = "Frontend"
        elif "devops" in skills_l or "docker" in skills_l or "kubernetes" in skills_l or "aws" in skills_l or "ci/cd" in skills_l or "jenkins" in skills_l or "devops" in role_l:
            classification = "DevOps"
        elif "pitch" in skills_l or "present" in skills_l or "business" in skills_l or "communication" in skills_l or "speaker" in skills_l or "presenter" in role_l:
            classification = "Presenter"
        else:
            # Default to Backend if there's python, or just as a safe fallback
            classification = "Backend"

        return {
            "classification": classification
        }
