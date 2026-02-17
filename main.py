from fastapi import FastAPI
import models, database
from routers import auth, tests
from fastapi.middleware.cors import CORSMiddleware


models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="LMS Python 3.14 Edition")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(tests.router)

@app.get("/")
def home():
    return {"message": "API is working"}
