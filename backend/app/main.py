from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth import router as auth_router
from app.study_plans import router as study_plans_router
from app.tasks import router as tasks_router

app = FastAPI(title="StudySync AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

app.include_router(tasks_router)
app.include_router(auth_router)
app.include_router(study_plans_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}