from fastapi import FastAPI
import models, database
from routers import auth, tests

# Создаем БД
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="LMS Python 3.14 Edition")

app.include_router(auth.router)
app.include_router(tests.router)

@app.get("/")
def home():
    return {"message": "API is working"}
