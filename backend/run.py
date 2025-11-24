import uvicorn
import os

if __name__ == "__main__":
    # Initialize database
    from scripts.init_db import init_database
    print("Initializing database...")
    init_database()
    
    # Run the application
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0", 
        port=8000,
        reload=True,
        log_level="info"
    )