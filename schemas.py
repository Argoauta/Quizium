from pydantic import BaseModel, EmailStr, field_validator
from typing import List
from models import UserRole


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов")
        return v


# Отдельная схема для логина — role не нужна
class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: UserRole

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class QuestionCreate(BaseModel):
    text: str
    correct_answer: str


class QuestionResponse(BaseModel):
    id: int
    text: str
    # correct_answer намеренно не возвращается студентам

    class Config:
        from_attributes = True


class TestCreate(BaseModel):
    title: str
    questions: List[QuestionCreate]


class TestResponse(BaseModel):
    id: int
    title: str
    questions: List[QuestionResponse]

    class Config:
        from_attributes = True


class AnswerAttempt(BaseModel):
    question_id: int
    answer_text: str


class TestSubmission(BaseModel):
    test_id: int
    answers: List[AnswerAttempt]


class TestResultResponse(BaseModel):
    total_questions: int
    correct_answers: int
    score_percentage: float
