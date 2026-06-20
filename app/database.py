from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError

from app.config import settings

# If using sqlite, check_same_thread needs to be False
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

# Master database engine for user logins
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """
    Yields a connection session to the Master database (users table).
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Token scheme for tenant dependency
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

def get_tenant_db(token: str = Depends(oauth2_scheme)):
    """
    Dependency to dynamically route queries to the user's isolated tenant database.
    Seeds 12 developers (Owner + 11 mock accounts) if newly created.
    """
    from app import models
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    # 1. Fetch user credentials from Master database
    db_master = SessionLocal()
    try:
        user = db_master.query(models.User).filter(models.User.email == email).first()
        if user is None:
            raise credentials_exception
        user_id = user.id
    finally:
        db_master.close()
        
    # 2. Establish connection to Tenant-specific SQLite database
    tenant_db_url = f"sqlite:///./hackmatch_tenant_{user_id}.db"
    tenant_engine = create_engine(tenant_db_url, connect_args=connect_args)
    
    # 3. Create all tables in tenant DB if not existing
    Base.metadata.create_all(bind=tenant_engine)
    
    TenantSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=tenant_engine)
    db = TenantSessionLocal()
    
    try:
        # 4. If new tenant database, run auto-seeder
        profile_count = db.query(models.Profile).count()
        if profile_count == 0:
            seed_tenant_data(db, user_id, email)
            
        yield db
    finally:
        db.close()

def seed_tenant_data(db, owner_id: int, owner_email: str):
    """
    Helper to seed a new tenant database with the owner's profile 
    and 11 diverse developer profiles.
    """
    from app import models
    
    owner_name = owner_email.split("@")[0].capitalize()
    
    # Seed profiles list
    mock_students = [
        # 1. Owner Profile
        {
            "user_id": owner_id,
            "full_name": owner_name,
            "skills": "Python, FastAPI, SQL, HTML, CSS",
            "bio": "I am the owner of this tenant environment. Let's form some awesome hackathon teams!",
            "interests": "AI, Fintech, Web Apps",
            "experience_years": 2,
            "availability": "Full-time",
            "github_username": f"{owner_name.lower()}_owner",
            "github_score": 75,
            "github_tech": "Python, HTML, CSS",
            "repos": 10,
            "stars": 12,
            "contribs": 140
        },
        # Mock 2
        {
            "user_id": -2,
            "full_name": "Bob Jones",
            "skills": "JavaScript, React, HTML5, CSS3, TailwindCSS, VueJS",
            "bio": "Frontend enthusiast. Love building pixel-perfect, responsive web interfaces with React and Tailwind.",
            "interests": "EdTech, Social Impact, Creative Coding",
            "experience_years": 2,
            "availability": "Full-time",
            "github_username": "bob_code",
            "github_score": 75,
            "github_tech": "JavaScript, React, CSS",
            "repos": 12,
            "stars": 15,
            "contribs": 250
        },
        # Mock 3
        {
            "user_id": -3,
            "full_name": "Charlie Brown",
            "skills": "Python, PyTorch, Jupyter, Scikit-Learn, TensorFlow, NLP",
            "bio": "Machine learning researcher. Specializing in natural language processing and computer vision systems.",
            "interests": "AI Integrations, Healthcare, BioTech",
            "experience_years": 4,
            "availability": "Full-time",
            "github_username": "charlie_ml",
            "github_score": 92,
            "github_tech": "Python, Jupyter Notebook, Shell",
            "repos": 22,
            "stars": 115,
            "contribs": 580
        },
        # Mock 4
        {
            "user_id": -4,
            "full_name": "Diana Prince",
            "skills": "Figma, UI/UX Design, CSS3, HTML5, Adobe Illustrator",
            "bio": "UI/UX designer transitioning into front-end styling. Focused on user research and sleek micro-animations.",
            "interests": "Fintech, EdTech, E-Commerce",
            "experience_years": 2,
            "availability": "Part-time",
            "github_username": "diana_designs",
            "github_score": 62,
            "github_tech": "HTML, CSS, Figma",
            "repos": 6,
            "stars": 8,
            "contribs": 90
        },
        # Mock 5
        {
            "user_id": -5,
            "full_name": "Ethan Hunt",
            "skills": "Docker, Kubernetes, AWS, Shell Scripting, CI/CD Pipelines",
            "bio": "DevOps expert. I like automate-everything. Jenkins, GitHub Actions, AWS cloud services are my playground.",
            "interests": "Developer Tools, Security, Web3",
            "experience_years": 5,
            "availability": "Full-time",
            "github_username": "ethan_devops",
            "github_score": 85,
            "github_tech": "Shell, Docker, Terraform",
            "repos": 20,
            "stars": 48,
            "contribs": 390
        },
        # Mock 6
        {
            "user_id": -6,
            "full_name": "Fiona Gallagher",
            "skills": "Public Speaking, Product Management, Pitching, Wireframing",
            "bio": "Non-technical product manager and presenter. I specialize in drafting value propositions and pitching to judges.",
            "interests": "Social Impact, Healthcare, Sustainability",
            "experience_years": 1,
            "availability": "Weekends",
            "github_username": "fiona_pitch",
            "github_score": 45,
            "github_tech": "Markdown, HTML",
            "repos": 4,
            "stars": 2,
            "contribs": 50
        },
        # Mock 7
        {
            "user_id": -7,
            "full_name": "George Costanza",
            "skills": "Java, Spring Boot, Hibernate, MySQL, Docker",
            "bio": "Java backend developer. Experienced in corporate software design but loves the fast-paced nature of hackathons.",
            "interests": "Fintech, E-Commerce, Developer Tools",
            "experience_years": 3,
            "availability": "Part-time",
            "github_username": "george_j",
            "github_score": 70,
            "github_tech": "Java, SQL",
            "repos": 10,
            "stars": 12,
            "contribs": 150
        },
        # Mock 8
        {
            "user_id": -8,
            "full_name": "Hannah Baker",
            "skills": "JavaScript, Vue.js, Bootstrap 5, WebSockets, HTML5",
            "bio": "Frontend designer focused on Vue.js and live-data connections. Eager to construct dynamic, real-time dashboards.",
            "interests": "Creative Coding, Social Impact, EdTech",
            "experience_years": 2,
            "availability": "Full-time",
            "github_username": "hannah_vue",
            "github_score": 78,
            "github_tech": "JavaScript, Vue, HTML",
            "repos": 14,
            "stars": 22,
            "contribs": 290
        },
        # Mock 9
        {
            "user_id": -9,
            "full_name": "Ian Malcolm",
            "skills": "Python, Pandas, TensorFlow, Data Visualization, Numpy",
            "bio": "Data scientist with chaos theory fascination. I love modeling chaotic datasets and building intelligent analytics.",
            "interests": "Healthcare, Sustainability, BioTech",
            "experience_years": 3,
            "availability": "Full-time",
            "github_username": "ian_chaos",
            "github_score": 82,
            "github_tech": "Python, Jupyter Notebook",
            "repos": 15,
            "stars": 55,
            "contribs": 310
        },
        # Mock 10
        {
            "user_id": -10,
            "full_name": "Julia Roberts",
            "skills": "Figma, Adobe Suite, CSS, Graphic Design",
            "bio": "Creative art director. Love making high-fidelity layouts, customized animations, and designing beautiful pitch slides.",
            "interests": "EdTech, E-Commerce, Creative Coding",
            "experience_years": 3,
            "availability": "Weekends",
            "github_username": "julia_creative",
            "github_score": 58,
            "github_tech": "CSS, HTML",
            "repos": 5,
            "stars": 6,
            "contribs": 75
        },
        # Mock 11
        {
            "user_id": -11,
            "full_name": "Kevin Bacon",
            "skills": "CI/CD, Terraform, GCP, Kubernetes, Go, Bash",
            "bio": "Cloud-native security engineer. I build resilient hosting architectures and handle container security policies.",
            "interests": "Developer Tools, Security, Web3",
            "experience_years": 4,
            "availability": "Full-time",
            "github_username": "kevin_b",
            "github_score": 89,
            "github_tech": "Go, Shell, HCL",
            "repos": 19,
            "stars": 88,
            "contribs": 460
        },
        # Mock 12
        {
            "user_id": -12,
            "full_name": "Laura Croft",
            "skills": "Technical Pitching, Pitch Deck Design, Markdown, English",
            "bio": "Business strategist and public presenter. I draft competitive business plans and deliver high-energy slides.",
            "interests": "Sustainability, EdTech, Fintech",
            "experience_years": 2,
            "availability": "Full-time",
            "github_username": "laura_pitch",
            "github_score": 50,
            "github_tech": "Markdown",
            "repos": 5,
            "stars": 4,
            "contribs": 80
        }
    ]

    for student in mock_students:
        profile = models.Profile(
            user_id=student["user_id"],
            full_name=student["full_name"],
            skills=student["skills"],
            bio=student["bio"],
            interests=student["interests"],
            experience_years=student["experience_years"],
            availability=student["availability"],
            github_username=student["github_username"]
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)

        # Create GitHub stats analysis
        git_anal = models.GithubAnalysis(
            profile_id=profile.id,
            score=student["github_score"],
            technologies=student["github_tech"],
            public_repos=student["repos"],
            stars=student["stars"],
            contributions_estimate=student["contribs"]
        )
        db.add(git_anal)
        db.commit()
