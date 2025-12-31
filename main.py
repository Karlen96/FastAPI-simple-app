import os
from fastapi import FastAPI
from database import Base, engine
from controllers.auth_controller import auth_controller
from create_db import create_database
from middlewares import cors_middleware
from middlewares import static_middleware

app = FastAPI()

if not os.getenv("ENV"):
    os.environ["ENV"] = "dev"

cors_middleware.add(app)
static_middleware.add(app)

# Try to create database, but don't fail if it's not available
try:
    create_database()
except Exception as e:
    print(f"Warning: Could not create database: {e}")
    print("Continuing anyway - database might already exist or PostgreSQL might not be running")

# Initialize the database
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"Warning: Could not create tables: {e}")
    print("Make sure PostgreSQL is running and database connection is configured correctly")

# Include routers
app.include_router(auth_controller.router, prefix="/auth", tags=["auth"])
