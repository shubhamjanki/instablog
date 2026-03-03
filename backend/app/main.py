from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import engine, Base
from .routers import reels

app = FastAPI(title="Insta Reels Blog API")

# configure CORS for frontend - allow origins from settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# include routers
app.include_router(reels.router, prefix="/api")

@app.on_event("startup")
def startup_event():
    # create database tables
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "Insta Reels Blog API is running"}
