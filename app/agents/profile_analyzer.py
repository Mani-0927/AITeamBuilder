import json
from app.agents.base import call_gemini

class ProfileAnalyzerAgent:
    def __init__(self):
        self.name = "Profile Analyzer Agent"

    def analyze(self, profile_data: dict, github_data: dict) -> dict:
        """
        Analyzes student skills, bio, experience, and GitHub metrics.
        Returns:
            {
                "strengths": str (bullet points),
                "weaknesses": str (bullet points),
                "suggested_role": str
            }
        """
        skills = profile_data.get("skills", "")
        bio = profile_data.get("bio", "")
        interests = profile_data.get("interests", "")
        experience = profile_data.get("experience_years", 0)
        availability = profile_data.get("availability", "Full-time")
        
        github_score = github_data.get("score", 0)
        github_tech = github_data.get("technologies", "")

        prompt = f"""
        You are a Student Profile Analyzer Agent for hackathons.
        Analyze the following student details and GitHub analysis:
        - Skills: {skills}
        - Bio: {bio}
        - Interests: {interests}
        - Experience: {experience} years
        - Availability: {availability}
        - GitHub Score: {github_score}/100
        - GitHub Technologies: {github_tech}

        Determine:
        1. A markdown list of 3-4 strengths (technical or soft skills).
        2. A markdown list of 2-3 weaknesses or areas for improvement.
        3. A suggested hackathon team role (e.g. Backend Lead, UI/UX Designer, Frontend Developer, AI Engineer, DevOps Specialist, Project Presenter).

        Return ONLY a JSON object with this exact structure:
        {{
            "strengths": "- Strong backend development with FastAPI\\n- Solid understanding of SQLite databases\\n- Excellent git workflow",
            "weaknesses": "- Limited experience in frontend styling\\n- Needs support in pitching/presentation",
            "suggested_role": "Backend Developer"
        }}
        """

        system_instruction = "You are a professional hackathon team advisor agent. Analyze student metrics and output strengths, weaknesses, and a suggested role. Output strict valid JSON only, without markdown wraps."

        gemini_response = call_gemini(prompt, system_instruction=system_instruction, json_mode=True)

        if gemini_response:
            try:
                clean_json = gemini_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                return json.loads(clean_json.strip())
            except Exception:
                pass # Fallback to local rule-based engine below

        # Rule-based fallback logic
        strengths_list = []
        weaknesses_list = []
        
        # Determine Strengths
        skills_lower = skills.lower()
        if "python" in skills_lower or "fastapi" in skills_lower or "django" in skills_lower:
            strengths_list.append("Strong python programming and API design capability")
        if "javascript" in skills_lower or "react" in skills_lower or "vue" in skills_lower or "html" in skills_lower:
            strengths_list.append("Capable of building responsive frontend user interfaces")
        if "ml" in skills_lower or "machine learning" in skills_lower or "tensorflow" in skills_lower or "pytorch" in skills_lower or "ai" in skills_lower:
            strengths_list.append("Expertise in integrating AI, Machine Learning, and data modeling")
        if "figma" in skills_lower or "design" in skills_lower or "css" in skills_lower or "ui" in skills_lower:
            strengths_list.append("Creative designer with a strong sense of UI/UX layouts")
        if experience >= 3:
            strengths_list.append(f"Highly experienced developer with {experience} years of coding practice")
        if github_score > 70:
            strengths_list.append(f"Active open-source contributor with high GitHub score ({github_score})")
            
        # Guarantee at least some strengths
        if not strengths_list:
            strengths_list.append("Quick learner with solid foundational skills")
            strengths_list.append("Eager to collaborate and contribute to the code")
            
        # Determine Weaknesses
        if "css" not in skills_lower and "react" not in skills_lower and "javascript" not in skills_lower:
            weaknesses_list.append("Limited frontend implementation or UI styling experience")
        if "python" not in skills_lower and "sql" not in skills_lower and "java" not in skills_lower and "node" not in skills_lower:
            weaknesses_list.append("Requires assistance setting up backend endpoints and server architectures")
        if "present" not in skills_lower and "pitch" not in skills_lower and "english" not in skills_lower and "public speaking" not in skills_lower:
            weaknesses_list.append("May struggle with high-pressure project pitching or presentations")
        if experience < 1:
            weaknesses_list.append("New to hackathons, could be overwhelmed by rapid prototyping")
            
        if not weaknesses_list:
            weaknesses_list.append("Could benefit from broader testing experience")
            weaknesses_list.append("May need alignment sessions to adapt to fast-changing scopes")

        # Determine Suggested Role
        suggested_role = "Generalist Developer"
        if "ml" in skills_lower or "ai" in skills_lower or "machine learning" in skills_lower or "pytorch" in skills_lower or "tensorflow" in skills_lower:
            suggested_role = "AI/ML Engineer"
        elif "figma" in skills_lower or "design" in skills_lower or "ui/ux" in skills_lower:
            suggested_role = "UI/UX Designer"
        elif "css" in skills_lower or "react" in skills_lower or "vue" in skills_lower or "frontend" in skills_lower:
            suggested_role = "Frontend Developer"
        elif "python" in skills_lower or "fastapi" in skills_lower or "django" in skills_lower or "sql" in skills_lower or "backend" in skills_lower or "node" in skills_lower:
            suggested_role = "Backend Developer"
        elif "devops" in skills_lower or "docker" in skills_lower or "kubernetes" in skills_lower or "aws" in skills_lower:
            suggested_role = "DevOps Specialist"
        elif "pitch" in skills_lower or "present" in skills_lower or "product" in skills_lower or "business" in skills_lower:
            suggested_role = "Product Presenter"

        return {
            "strengths": "\n".join(f"- {s}" for s in strengths_list),
            "weaknesses": "\n".join(f"- {w}" for w in weaknesses_list),
            "suggested_role": suggested_role
        }
