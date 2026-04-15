import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()

# 1. Fetch the Database URL (which contains your user and password)
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# 2. Create the SQLAlchemy Engine (The actual connection to Postgres)
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 3. Create a Session factory (Used to talk to the database in your routes)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Create a Base class (You will use this later to define your SQL tables)
Base = declarative_base()

# 5. Helper function to use in your FastAPI routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()