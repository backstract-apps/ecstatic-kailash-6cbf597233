

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-04d5f84cb7e34897bb4fd72a8c7dfe83-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzg0ODQ2OTAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUxNWYyLWExMDEtNzk1OC1hNWEyLTJhOTFhYzZjYjQ2NSJdfSwicnciOnsibnMiOlsiMDE5ZTE1ZjItYTEwMS03OTU4LWE1YTItMmE5MWFjNmNiNDY1Il19fSwicmlkIjoiZGQyMTI1MTUtZDc0YS00NDZiLWE3ZWItZWU2N2M5YjYxMWJiIn0.tKXdWsNpMw3scctRyYvQfzX8fLc6zSS_S4TK9GodxtuX2T3Gw-DwzJz7FHIdLup5t0xt9KPYGA-jTlJ1BoP3DQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

