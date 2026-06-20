from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os

from app.database import engine, Base
from app.routes import auth, profiles, teams, analytics

# Ensure database tables exist at start
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HackMatch AI API",
    description="Agentic AI Platform for Hackathon Team Formation",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(auth.router, prefix="/api")
app.include_router(profiles.router, prefix="/api")
app.include_router(teams.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")

# Ensure static directory exists
static_path = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_path):
    os.makedirs(static_path)

# Serve Frontend static assets
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def redirect_to_frontend():
    """
    Redirects root requests to the static index page.
    """
    return RedirectResponse(url="/static/index.html")
