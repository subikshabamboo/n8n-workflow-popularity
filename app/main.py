from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.databases.database import init_db
from app.scheduler.jobs import start_scheduler
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="n8n Workflow Popularity API",
    description="API for tracking popular n8n workflows across YouTube, Forum, and Google Trends",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api", tags=["workflows"])

# Global scheduler variable
scheduler = None

@app.on_event("startup")
async def startup_event():
    """Initialize database and start scheduler on startup"""
    global scheduler
    
    logger.info("Initializing database...")
    await init_db()
    logger.info("Database initialized successfully")
    
    # Start the scheduler
    logger.info("Starting automated collection scheduler...")
    scheduler = start_scheduler()
    logger.info("Scheduler started - Daily collection at 2:00 AM")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global scheduler
    if scheduler:
        scheduler.shutdown()
        logger.info("Scheduler shut down")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "n8n Workflow Popularity API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "workflows": "/api/workflows",
            "stats": "/api/stats",
            "health": "/api/health"
        },
        "automation": {
            "scheduler": "active",
            "frequency": "daily at 2:00 AM",
            "next_run": "Automatically scheduled"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)