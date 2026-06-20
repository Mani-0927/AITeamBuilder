# HackMatch AI

HackMatch AI is a complete, multi-agent AI hackathon team formation platform. It intelligently evaluates students' skills, experience levels, GitHub metrics, schedule availabilities, and project interests to automatically construct highly balanced, cross-functional teams, assign hackathon titles, predict project success probabilities, flag operational friction points, and recommend tailored software ideas with full natural-language explainability reports.

---

## 🛠️ Tech Stack

- **Backend Framework**: FastAPI (Python)
- **Database Engine**: SQLite
- **ORM / Models**: SQLAlchemy
- **AI Core Orchestration**: Google Gemini API (via `google-generativeai` SDK)
- **CSS Styling Framework**: Bootstrap 5 + Custom Glassmorphic Dark UI
- **Frontend Layer**: HTML5, CSS Variables, and Vanilla Javascript (ES6)

---

## 🧠 Multi-Agent Cooperation Architecture

HackMatch AI leverages **10 specialized AI agents** that run sequentially or in dependency structures, passing state data down the pipeline:

1. **GitHub Analyzer Agent**: Scans a student's public repos, calculates star-counts, estimates annual commits, and identifies main programming languages.
2. **Profile Analyzer Agent**: Takes user profile details (bio, experience years, skills) and GitHub statistics to list core technical strengths and weaknesses.
3. **Skill Classification Agent**: Map developers to exactly one of six domains: *Frontend, Backend, AI/ML, UI/UX, DevOps, or Presenter*.
4. **Compatibility Agent**: Evaluates team chemistry scores (0-100) between every pair of students, looking for complementary roles and schedule alignments.
5. **Team Formation Agent**: Clusters the active developers into balanced teams of size K (typically 3 or 4), ensuring skill-stack coverage.
6. **Role Assignment Agent**: Reviews the final members inside a formed team and delegates hackathon roles (e.g., Team Lead, Frontend Architect, AI Lead) and lists specific milestones.
7. **Success Prediction Agent**: Predicts the team's prototype delivery score (0-100%) and provides a quantitative rationale.
8. **Conflict Detection Agent**: Flags risks (like schedule mismatches or missing backend engineers) and lists severity warnings.
9. **Project Recommendation Agent**: Generates 3 custom project ideas suitable for the team's combined technical footprint.
10. **Explainability Agent**: Compiles the entire system trace into a beautiful markdown report explaining the rationale behind all grouping and role-allocation choices.

---

## 📂 Project Structure

```
C:\Users\Mani Sharma\OneDrive\Desktop\AITeamBuilder\
├── .env.example          # Environment variables template
├── requirements.txt      # Python dependencies
├── README.md             # Project documentation
├── seed.py               # Database seeder (inserts 12 developer profiles)
├── main.py               # FastAPI entrypoint file
├── app/
│   ├── config.py         # Config loader
│   ├── database.py       # SQLAlchemy engine and session setup
│   ├── models.py         # Database model schemas
│   ├── schemas.py        # Pydantic schemas for data validation
│   ├── security.py       # Password hashing & JWT utility methods
│   ├── routes/
│   │   ├── auth.py       # Login/Register endpoints
│   │   ├── profiles.py   # User profiles & Github analysis trigger
│   │   ├── teams.py      # Team views and event-log stream
│   │   └── analytics.py  # Dashboard statistics counters
│   └── agents/
│       ├── base.py       # Base Gemini API wrapper & rule-based fallback
│       ├── github_analyzer.py
│       ├── profile_analyzer.py
│       ├── skill_classifier.py
│       ├── compatibility_agent.py
│       ├── team_formation.py
│       ├── role_assignment.py
│       ├── success_predictor.py
│       ├── conflict_detector.py
│       ├── project_recommender.py
│       ├── explainability.py
│       └── orchestrator.py  # Coordinates the 10-agent pipeline
└── static/               # Glassmorphic Frontend
    ├── index.html        # Landing page (Sign-in / registration)
    ├── dashboard.html    # Profile controls and GitHub synchronization
    ├── teams.html        # Team Board & Live Agent Console
    ├── css/
    │   └── styles.css    # Premium CSS design properties
    └── js/
        ├── auth.js       # Authenticated request handlers
        └── app.js        # Dynamic HTML builders & fetch stream parser
```

---

## 🚀 Setup & Run Instructions

### 1. Clone & Initialize Environment
Ensure Python 3.10+ is installed on your Windows system. In your shell, navigate to the project directory:

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate
```

### 2. Install Dependencies
Install all required libraries using `pip`:

```powershell
pip install -r requirements.txt
```

### 3. Setup Configuration
A template `.env` file has already been prepared. If you want the agents to call the live Google Generative AI servers, edit the `.env` file and insert your API key:
```env
DATABASE_URL=sqlite:///./hackmatch.db
JWT_SECRET_KEY=dev-secret-key-for-local-testing-xyz-987654321
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Gemini API Key (If omitted, agents will gracefully execute local fallback logic)
GEMINI_API_KEY=your_gemini_api_key_here
```
*Note: If no API key is specified, the application will use the built-in deterministic fallback logic to populate scores and explanations, meaning the system is 100% operational out-of-the-box!*

### 4. Seed the Database
Populate the SQLite database with 12 diverse developer accounts (mock credentials will all have the password `password123`):

```powershell
python seed.py
```

### 5. Launch the FastAPI Server
Run the FastAPI development server:

```powershell
uvicorn main:app --reload
```

### 6. Open the Application
Navigate to [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your web browser.

You can log in immediately using any of the seed accounts:
- **Email**: `alice@hackmatch.ai` | **Password**: `password123`
- **Email**: `bob@hackmatch.ai` | **Password**: `password123`
- **Email**: `charlie@hackmatch.ai` | **Password**: `password123`
- ...and so on.

Navigate to the **Team Board** tab and click **Form Hackathon Teams** to watch the agents execute in the scrolling terminal!
