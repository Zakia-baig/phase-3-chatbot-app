from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.chat import router as chat_router
from .api.tasks import router as tasks_router  # Import tasks router
from .services.database import create_db_and_tables
import os

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional


def create_app():
    """
    Create and configure the FastAPI application
    """
    app = FastAPI(
        title="Todo AI Chatbot API",
        description="API for the bilingual Todo AI Chatbot",
        version="1.0.0"
    )

    # Add CORS middleware
    frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[frontend_origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(chat_router, prefix="/api")
    app.include_router(tasks_router, prefix="/api")  # Include tasks router

    @app.on_event("startup")
    def startup_event():
        """
        Initialize database tables on startup
        """
        print("Initializing database tables...")
        try:
            create_db_and_tables()
            print("Database tables initialized successfully.")
        except Exception as e:
            print(f"Error initializing database tables: {str(e)}")
            import traceback
            traceback.print_exc()

    @app.get("/")
    def read_root():
        """
        Health check endpoint
        """
        return {"status": "healthy", "service": "Todo AI Chatbot Backend"}

    return app


# Create the application instance
app = create_app()


# For running with uvicorn directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)