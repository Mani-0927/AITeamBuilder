import datetime
from app.database import engine, SessionLocal, Base
from app import models
from app.security import get_password_hash

def seed_db():
    # 1. Initialize tables
    print("Initializing SQLite database tables...")
    Base.metadata.drop_all(bind=engine) # Start fresh
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 2. Mock Students Data
        mock_students = [
            {
                "email": "alice@hackmatch.ai",
                "full_name": "Alice Smith",
                "skills": "Python, FastAPI, SQLite, Docker, PostgreSQL",
                "bio": "Backend engineer passionate about high-performance REST APIs and databases. Love hacking with Python.",
                "interests": "AI Integrations, Fintech, Developer Tools",
                "experience_years": 3,
                "availability": "Full-time",
                "github_username": "alicesmith_dev",
                "github_score": 88,
                "github_tech": "Python, Docker, SQL",
                "repos": 18,
                "stars": 34,
                "contribs": 420
            },
            {
                "email": "bob@hackmatch.ai",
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
            {
                "email": "charlie@hackmatch.ai",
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
            {
                "email": "diana@hackmatch.ai",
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
            {
                "email": "ethan@hackmatch.ai",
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
            {
                "email": "fiona@hackmatch.ai",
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
            {
                "email": "george@hackmatch.ai",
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
            {
                "email": "hannah@hackmatch.ai",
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
            {
                "email": "ian@hackmatch.ai",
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
            {
                "email": "julia@hackmatch.ai",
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
            {
                "email": "kevin@hackmatch.ai",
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
            {
                "email": "laura@hackmatch.ai",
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

        print("Seeding Users in Master Database...")
        for student in mock_students:
            # Check if user already exists
            existing_user = db.query(models.User).filter(models.User.email == student["email"]).first()
            if not existing_user:
                # Hash default password: password123
                hashed_pw = get_password_hash("password123")
                user = models.User(
                    email=student["email"],
                    hashed_password=hashed_pw
                )
                db.add(user)
                db.commit()

        print("Database seeded successfully with 12 student user accounts!")
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
