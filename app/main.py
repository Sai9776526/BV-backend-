from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth

from app.routers import admin

from app.routers import public

from app.routers import admin_images


from app.models import user,otp
from app.core.database import engine,Base

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Organic Mushrooms API",
    description="Backend API for organic mushrooms e-commerce platform",
    version="1.0.0"
)

# CORS (important for Next.js frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # later restrict to frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)

app.include_router(admin.router)

app.include_router(public.router)

app.include_router(admin_images.router)

# Health check (optional but useful)
@app.get("/health")
def health_check():
    return {"status": "ok"}
