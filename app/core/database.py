from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import URL
# from config import DATABASES


SQLALCHEMY_DATABASE_URL = URL.create(
    "mssql+pyodbc",
    username="sa",
    password="Indi@2025#dsql",
    host="160.187.80.64",
    port=15345,
    database="bbpstest",
    query={
        "driver": "ODBC Driver 17 for SQL Server",
        "TrustServerCertificate": "yes",
        # "authentication": "ActiveDirectoryIntegrated",
    },
)


engine = create_engine(
    SQLALCHEMY_DATABASE_URL, pool_pre_ping=True
)

# SessionLocal() creates a new database session.
# It is needed to interact with the database.

SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

Base=declarative_base()

# crate dependency
def get_db():
    # db=models.SessionLocal()
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()