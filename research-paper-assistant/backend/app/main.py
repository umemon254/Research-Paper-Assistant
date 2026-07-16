from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import engine, Base
from app.api import routes_upload, routes_papers, routes_compare, routes_gaps, routes_export

# Create all tables on startup (SQLite file will be created automatically)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Research Paper Comparison Assistant",
    description="Upload academic papers, compare methodology/limitations, find research gaps.",
    version="1.0.0",
)

# Allow the Streamlit / React frontend to call this API from a different port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_upload.router)
app.include_router(routes_papers.router)
app.include_router(routes_compare.router)
app.include_router(routes_gaps.router)
app.include_router(routes_export.router)


@app.get("/")
def root():
    return {"status": "ok", "message": "Research Paper Comparison Assistant API is running"}
