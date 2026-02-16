from pydantic import BaseModel, EmailStr
from typing import List, Optional
from models import UserRole


# --- Схемы для Пользователей ---

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: UserRole

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# --- Схемы для Тестов и Вопросов ---

class QuestionCreate(BaseModel):
    text: str
    correct_answer: str


class QuestionResponse(BaseModel):
    id: int
    text: str

    # correct_answer НЕ отдаем в этой схеме, чтобы ученики не видели его в API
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


# --- Схемы для выполнения теста (Submit) ---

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