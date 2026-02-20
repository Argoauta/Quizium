import os
from fastapi import FastAPI
from fastapi.security import HTTPBearer
import models, database
from routers import auth, tests
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Quizium API")

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(tests.router)


@app.get("/")
def home():
    return {"message": "API is working"}


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Quizium API",
        version="1.0.0",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    # Применяем замок только к защищённым эндпоинтам (не к /auth/register и /auth/login)
    for path, path_item in openapi_schema["paths"].items():
        for method, operation in path_item.items():
            if path in ["/auth/register", "/auth/login", "/"]:
                continue
            operation["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi
