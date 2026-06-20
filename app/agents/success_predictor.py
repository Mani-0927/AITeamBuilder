import json
from app.agents.base import call_gemini

class SuccessPredictorAgent:
    def __init__(self):
        self.name = "Success Prediction Agent"

    def predict(self, team_members: list, assigned_roles: list, compatibility_scores: list) -> dict:
        """
        Predicts team success probability and provides rationale.
        """
        # Build structure for prompting
        members_summary = []
        for m in team_members:
            members_summary.append({
                "name": m.full_name,
                "role": m.current_role,
                "experience": f"{m.experience_years} years",
                "github_score": m.github_analysis.score if m.github_analysis else 50
            })

        # Calculate average compatibility for this team
        compat_scores = []
        member_ids = [m.id for m in team_members]
        for c in compatibility_scores:
            if c.profile_a_id in member_ids and c.profile_b_id in member_ids:
                compat_scores.append(c.score)
        
        avg_compat = sum(compat_scores) / len(compat_scores) if compat_scores else 70.0

        prompt = f"""
        You are the Hackathon Success Prediction Agent.
        Analyze the following team composition and determine a success probability (0% to 100%) and a concise 2-3 sentence rationale:

        Team Members:
        {json.dumps(members_summary, indent=2)}

        Role Assignments:
        {json.dumps(assigned_roles, indent=2)}

        Average Pairwise Compatibility Score: {avg_compat:.1f}/100

        Consider:
        - Role coverage: Does the team have both Frontend and Backend skills? Is there an AI/ML developer or a Presenter?
        - Experience: Is the average experience high?
        - Compatibility: Is the average compatibility score high?
        - GitHub score: Are the members active on GitHub?

        Return ONLY a JSON object:
        {{
            "probability": 88.5,
            "rationale": "The team displays high role coverage with dedicated backend, frontend, and design leads. A high average compatibility score suggests strong collaboration, while the presence of experienced members mitigates developer blockages."
        }}
        """

        system_instruction = "You are a quantitative prediction agent. Output JSON containing the success probability and a technical rationale."

        gemini_response = call_gemini(prompt, system_instruction=system_instruction, json_mode=True)

        if gemini_response:
            try:
                clean_json = gemini_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                data = json.loads(clean_json.strip())
                prob = float(data.get("probability", 75.0))
                data["probability"] = max(0.0, min(100.0, prob))
                return data
            except Exception:
                pass # Fallback to local rule-based engine below

        # Rule-based fallback logic
        prob = 60.0 # base score
        reasons = []

        # 1. Role coverage check
        roles_present = [m.current_role for m in team_members]
        has_frontend = "Frontend" in roles_present or "UI/UX" in roles_present
        has_backend = "Backend" in roles_present or "DevOps" in roles_present
        has_aiml = "AI/ML" in roles_present
        has_presenter = "Presenter" in roles_present

        if has_frontend and has_backend:
            prob += 15.0
            reasons.append("Excellent core tech stack coverage (Frontend + Backend)")
        elif has_backend:
            prob += 5.0
            reasons.append("Solid backend presence but lacks dedicated frontend rendering")
        elif has_frontend:
            prob += 5.0
            reasons.append("Good interface skills but backend capabilities are weak")

        if has_aiml:
            prob += 5.0
            reasons.append("AI/ML integration capability present")
        if has_presenter:
            prob += 5.0
            reasons.append("Dedicated pitcher to handle demonstration phase")

        # 2. Compatibility factor
        if avg_compat >= 80:
            prob += 10.0
            reasons.append("High team chemistry rating")
        elif avg_compat < 60:
            prob -= 8.0
            reasons.append("Possible scheduling or collaboration friction")

        # 3. Experience check
        exp_years = [m.experience_years for m in team_members]
        avg_exp = sum(exp_years) / len(exp_years) if exp_years else 0
        if avg_exp >= 2.5:
            prob += 8.0
            reasons.append("Experienced average developer age")
        elif avg_exp < 1.0:
            prob -= 5.0
            reasons.append("Mainly junior developers, might face execution bottlenecks")

        # 4. GitHub contribution check
        scores = [m.github_analysis.score for m in team_members if m.github_analysis]
        avg_git = sum(scores) / len(scores) if scores else 50
        if avg_git >= 75:
            prob += 5.0
            reasons.append("Highly active GitHub contributions")

        final_prob = max(10.0, min(99.0, prob))
        rationale_str = f"Estimated success probability is {final_prob}%. " + ", ".join(reasons) + "."

        return {
            "probability": final_prob,
            "rationale": rationale_str
        }
