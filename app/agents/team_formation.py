import json
import logging
from app.agents.base import call_gemini

logger = logging.getLogger("hackmatch.agents.team_formation")

class TeamFormationAgent:
    def __init__(self):
        self.name = "Team Formation Agent"

    def form_teams(self, profiles: list, compatibility_scores: list, team_size: int = 3, theme: str | None = None) -> list:
        """
        Groups profiles into balanced teams of size `team_size`.
        Input:
            profiles: list of dicts/objects representing student profiles
            compatibility_scores: list of compatibility scores (from DB or calculated)
            team_size: integer (2 to 5)
        Returns:
            list of lists: [[profile1, profile2, profile3], [profile4, ...]]
        """
        if not profiles:
            return []

        # Convert profiles list to dictionaries for serialization/local logic
        profile_dict_list = []
        for p in profiles:
            p_dict = {
                "id": p.id,
                "full_name": p.full_name,
                "skills": p.skills,
                "current_role": p.current_role or "Backend",
                "experience_years": p.experience_years,
                "interests": p.interests,
                "availability": p.availability
            }
            profile_dict_list.append(p_dict)

        # Structure compatibility scores for quick lookups
        compat_map = {}
        for c in compatibility_scores:
            key1 = (c.profile_a_id, c.profile_b_id)
            key2 = (c.profile_b_id, c.profile_a_id)
            compat_map[key1] = c.score
            compat_map[key2] = c.score

        # Prepare LLM prompt to see if Gemini can do advanced team formation
        profiles_json = json.dumps(profile_dict_list, indent=2)
        
        # Format a minimal version of compatibility scores to save token limit
        compact_scores = []
        for c in compatibility_scores[:50]:  # Limit to top scores
            compact_scores.append({
                "a": c.profile_a_id,
                "b": c.profile_b_id,
                "score": c.score
            })
        scores_json = json.dumps(compact_scores)

        theme_context = f"\nHackathon Project Theme Focus: '{theme}'" if theme else ""

        prompt = f"""
        You are the Hackathon Team Formation Agent.{theme_context}
        Your task is to form balanced hackathon teams of size approximately {team_size} from the following list of student profiles.
        Use the compatibility matrix scores where higher means better chemistry.
        Ensure skill diversity on each team (e.g. try to have at least one Frontend, one Backend, one UI/UX or AI/ML if available).
        {"Additionally, try to match students with skills or interests relevant to the target theme: " + theme if theme else ""}
        
        Students Profiles JSON:
        {profiles_json}

        Sample Compatibility Scores JSON:
        {scores_json}

        Form as many complete teams as possible. Place leftover students in teams to make sizes of {team_size} or {team_size + 1}. Every student MUST be assigned to exactly one team.

        Return ONLY a JSON list of lists of student IDs, representing the teams:
        [[1, 3, 5], [2, 4, 6, 7]]
        """

        system_instruction = "You are an algorithm agent that clusters developers into optimal teams based on compatibility and skills. Output ONLY a valid JSON list of lists of integers, no markdown, no explanation."

        gemini_response = call_gemini(prompt, system_instruction=system_instruction, json_mode=True)

        if gemini_response:
            try:
                clean_json = gemini_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                team_ids = json.loads(clean_json.strip())
                
                # Validation check: ensure it's a list of lists of integers
                if isinstance(team_ids, list) and all(isinstance(t, list) for t in team_ids):
                    # Ensure all profile IDs are unique and accounted for
                    all_assigned = []
                    valid_teams = []
                    for t in team_ids:
                        valid_t = [int(sid) for sid in t if int(sid) in [p["id"] for p in profile_dict_list]]
                        if valid_t:
                            valid_teams.append(valid_t)
                            all_assigned.extend(valid_t)
                    
                    # If most students are assigned, we'll patch missing ones
                    missing_ids = [p["id"] for p in profile_dict_list if p["id"] not in all_assigned]
                    if missing_ids and valid_teams:
                        # Append missing to the smallest team
                        for mid in missing_ids:
                            valid_teams.sort(key=len)
                            valid_teams[0].append(mid)
                            
                    # Construct return structure (list of actual profile models)
                    profile_lookup = {p.id: p for p in profiles}
                    final_teams = []
                    for t in valid_teams:
                        final_teams.append([profile_lookup[pid] for pid in t])
                    return final_teams
            except Exception as e:
                logger.error(f"Gemini Team Formation failed: {e}. Falling back to greedy solver.")

        # --- Deterministic Greedy Matchmaking Fallback ---
        profile_lookup = {p.id: p for p in profiles}
        unassigned_ids = [p.id for p in profiles]
        final_teams = []

        # Sort compatibility to find highest pairs
        sorted_compat = sorted(compatibility_scores, key=lambda x: x.score, reverse=True)

        while len(unassigned_ids) >= team_size:
            # Try to start team with the highest compatible unassigned pair
            team = []
            pair_found = False
            for score_obj in sorted_compat:
                a_id = score_obj.profile_a_id
                b_id = score_obj.profile_b_id
                if a_id in unassigned_ids and b_id in unassigned_ids:
                    team.append(a_id)
                    team.append(b_id)
                    unassigned_ids.remove(a_id)
                    unassigned_ids.remove(b_id)
                    pair_found = True
                    break
            
            # If no pair found (e.g. no compat entries), take first unassigned
            if not pair_found:
                first = unassigned_ids.pop(0)
                team.append(first)
                
            # Fill team up to team_size
            while len(team) < team_size and unassigned_ids:
                # Find unassigned user with highest compatibility to already selected team members
                best_candidate = None
                best_avg_score = -1
                
                for candidate_id in unassigned_ids:
                    # Calculate average compatibility with everyone currently in the team
                    sum_score = 0
                    count = 0
                    for member_id in team:
                        score_val = compat_map.get((candidate_id, member_id), 60.0) # default 60
                        sum_score += score_val
                        count += 1
                    
                    avg_score = sum_score / count if count > 0 else 60.0
                    
                    # Boost score if candidate provides a missing role
                    candidate_role = profile_lookup[candidate_id].current_role or "Backend"
                    team_roles = [profile_lookup[mid].current_role for mid in team]
                    if candidate_role not in team_roles:
                        avg_score += 15.0  # Encourage diversity!

                    if avg_score > best_avg_score:
                        best_avg_score = avg_score
                        best_candidate = candidate_id
                
                if best_candidate:
                    team.append(best_candidate)
                    unassigned_ids.remove(best_candidate)
                else:
                    break

            final_teams.append([profile_lookup[pid] for pid in team])

        # Distribute remaining unassigned students to existing teams
        if unassigned_ids:
            for uid in unassigned_ids:
                # Find the team where this user fits best (highest average compatibility)
                best_team_idx = 0
                best_avg = -1
                
                for idx, team in enumerate(final_teams):
                    sum_score = 0
                    for member in team:
                        sum_score += compat_map.get((uid, member.id), 60.0)
                    avg = sum_score / len(team)
                    if avg > best_avg:
                        best_avg = avg
                        best_team_idx = idx
                
                final_teams[best_team_idx].append(profile_lookup[uid])

        return final_teams
