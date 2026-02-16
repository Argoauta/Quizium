from argon2 import PasswordHasher
from authx import AuthX, AuthXConfig

ph = PasswordHasher()

# Конфиг для токенов
config = AuthXConfig(
    JWT_ALGORITHM="HS256",
    JWT_SECRET_KEY="MY_ULTRA_SECRET_KEY_2026",
    JWT_TOKEN_LOCATION=["headers"]
)
auth_handler = AuthX(config=config)

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(hashed: str, plain: str) -> bool:
    try:
        return ph.verify(hashed, plain)
    except:
        return False