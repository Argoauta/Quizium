from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, database, security

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=schemas.UserResponse)
async def register(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email уже используется")

    new_user = models.User(
        email=user.email,
        hashed_password=security.hash_password(user.password),
        role=user.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=schemas.Token)
async def login(creds: schemas.UserLogin, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.email == creds.email).first()

    if not user or not security.verify_password(user.hashed_password, creds.password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    token = security.create_access_token(user_id=user.id, role=user.role)
    return {"access_token": token, "token_type": "bearer"}
