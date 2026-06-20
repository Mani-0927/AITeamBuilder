import json
from app.agents.base import call_gemini

class CompatibilityAgent:
    def __init__(self):
        self.name = "Compatibility Agent"

    def calculate(self, profile_a: dict, profile_b: dict, theme: str | None = None) -> dict:
        """
        Calculates compatibility between two profiles.
        Returns:
            {
                "score": float (0-100),
                "reason": str
            }
        """
        theme_context = f"\nHackathon Project Theme Focus: '{theme}'" if theme else ""
        
        prompt = f"""
        You are a Hackathon Compatibility Agent.{theme_context}
        Compute a compatibility score (0 to 100) and a brief reason (1 sentence) for placing these two students on the same team:

        Student A:
        - Name: {profile_a.get("full_name")}
        - Skills: {profile_a.get("skills")}
        - Classification: {profile_a.get("current_role")}
        - Experience: {profile_a.get("experience_years")} years
        - Interests: {profile_a.get("interests")}
        - Availability: {profile_a.get("availability")}

        Student B:
        - Name: {profile_b.get("full_name")}
        - Skills: {profile_b.get("skills")}
        - Classification: {profile_b.get("current_role")}
        - Experience: {profile_b.get("experience_years")} years
        - Interests: {profile_b.get("interests")}
        - Availability: {profile_b.get("availability")}

        Rules:
        - Complementary skills (e.g. Backend + Frontend, or UI/UX + Backend) raise compatibility.
        - Identical roles with overlapping primary skills may lower compatibility slightly due to redundancy.
        - Shared interests and matching availability raise compatibility.
        - A mix of high experience and low experience is good (mentorship synergy).
        {"- Boost compatibility if their skills/interests strongly align with the target theme: " + theme if theme else ""}

        Return ONLY a JSON object:
        {{
            "score": 87.5,
            "reason": "Excellent complementarity with {profile_a.get("full_name")} (Backend) and {profile_b.get("full_name")} (Frontend), and both have a shared interest in AI."
        }}
        """

        system_instruction = "You are an agent that evaluates developer team compatibility. Output only JSON containing score and reason."

        gemini_response = call_gemini(prompt, system_instruction=system_instruction, json_mode=True)

        if gemini_response:
            try:
                clean_json = gemini_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                data = json.loads(clean_json.strip())
                score = float(data.get("score", 70.0))
                data["score"] = max(0.0, min(100.0, score))
                return data
            except Exception:
                pass # Fallback to local rule-based engine below

        # Rule-based fallback logic
        score = 65.0 # baseline
        reasons = []

        role_a = profile_a.get("current_role")
        role_b = profile_b.get("current_role")

        # 1. Skill complementarity check
        complementary_pairs = [
            ("Backend", "Frontend"),
            ("Backend", "UI/UX"),
            ("Frontend", "UI/UX"),
            ("Backend", "AI/ML"),
            ("Frontend", "AI/ML"),
            ("Presenter", "Backend"),
            ("Presenter", "Frontend"),
            ("Presenter", "AI/ML"),
            ("DevOps", "Backend")
        ]

        is_complementary = False
        if role_a != role_b:
            for r1, r2 in complementary_pairs:
                if (role_a == r1 and role_b == r2) or (role_a == r2 and role_b == r1):
                    is_complementary = True
                    break
            
            if is_complementary:
                score += 15.0
                reasons.append(f"Highly complementary roles: {role_a} and {role_b}")
            else:
                score += 8.0
                reasons.append("Different developer domains")
        else:
            score -= 5.0
            reasons.append(f"Overlapping roles (both are {role_a})")

        # 2. Availability matching
        avail_a = profile_a.get("availability")
        avail_b = profile_b.get("availability")
        if avail_a == avail_b:
            score += 10.0
            reasons.append(f"Matching schedules ({avail_a})")
        else:
            score -= 5.0
            reasons.append(f"Schedule mismatch ({avail_a} vs {avail_b})")

        # 3. Interest sharing
        interests_a = set([i.strip().lower() for i in (profile_a.get("interests") or "").split(",") if i.strip()])
        interests_b = set([i.strip().lower() for i in (profile_b.get("interests") or "").split(",") if i.strip()])
        common_interests = interests_a.intersection(interests_b)
        if common_interests:
            score += min(len(common_interests) * 4, 12)
            reasons.append(f"Shared interests in {', '.join(list(common_interests)[:2])}")

        # 4. Experience synergy
        exp_a = profile_a.get("experience_years", 0)
        exp_b = profile_b.get("experience_years", 0)
        if abs(exp_a - exp_b) >= 2 and (exp_a > 0 and exp_b > 0):
            score += 5.0
            reasons.append("Excellent senior-junior mentorship balance")

        # 5. Theme alignment boost
        if theme:
            theme_l = theme.lower().strip()
            skills_a = (profile_a.get("skills") or "").lower()
            skills_b = (profile_b.get("skills") or "").lower()
            
            match_a = theme_l in skills_a or theme_l in (profile_a.get("interests") or "").lower()
            match_b = theme_l in skills_b or theme_l in (profile_b.get("interests") or "").lower()
            
            if match_a or match_b:
                boost = 0.0
                if match_a: boost += 6.0
                if match_b: boost += 6.0
                score += boost
                reasons.append(f"Theme-aligned skillset ({theme})")

        # Cap score between 30 and 98 for realistic values
        final_score = max(30.0, min(98.0, score))
        reason_str = "; ".join(reasons) + "."

        return {
            "score": final_score,
            "reason": reason_str
        }
