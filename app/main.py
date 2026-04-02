from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router

app = FastAPI(
    title="MITRE ATT&CK API",
    description="A FastAPI application that serves threat intelligence data directly from the MITRE ATT&CK framework.",
    version="1.0.0",
)

# Standard CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the routes from the api module
app.include_router(api_router, prefix="/api/v1")

@app.get("/", tags=["Health"])
def health_check():
    """Returns the API health status and important links."""
    return {
        "status": "ok", 
        "message": "MITRE ATT&CK API is running successfully.",
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
