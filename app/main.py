import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

# Support both supported launch styles:
#   uvicorn app.main:app --reload   (from the project root)
#   uvicorn main:app --reload       (from the app directory)
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import Base, engine
from app.models import Appointment, Doctor, Patient  # noqa: F401
from app.routers import appointments, doctors, patients


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create the local schema when migrations have not been run yet."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Hospital Appointment Management API",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def root():
    return {"message": "Hospital Appointment API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(patients.router)
app.include_router(doctors.router)

app.include_router(appointments.router)
