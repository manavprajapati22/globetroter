from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from app.config import STATIC_DIR
from app.database import engine, Base
from app.seeds.seed_data import seed_database
from app.routers import auth, users, trips, itinerary, discovery, budget, sharing, community, admin

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB & Seed data on startup
    Base.metadata.create_all(bind=engine)
    seed_database()
    yield

app = FastAPI(
    title="GlobeTrotter Travel Planner API",
    description="Personalized travel-planning application for creating, organizing, visualizing, budgeting, and sharing multi-city trips.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(trips.router)
app.include_router(itinerary.router)
app.include_router(discovery.router)
app.include_router(budget.router)
app.include_router(sharing.router)
app.include_router(community.router)
app.include_router(admin.router)

# Mount Static assets
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Catch-all route to serve the SPA index.html for client-side navigation
@app.get("/{full_path:path}", response_class=HTMLResponse)
async def serve_spa(request: Request, full_path: str):
    # If request is an API request that 404ed, don't return HTML
    if full_path.startswith("api/"):
        return HTMLResponse(content='{"error": "API route not found"}', status_code=404, media_type="application/json")
    
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return HTMLResponse(content="<h1>GlobeTrotter frontend building...</h1>", status_code=200)
