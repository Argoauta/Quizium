from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, database, security

router = APIRouter(prefix="/tests", tags=["Tests"])


@router.post("/create", response_model=schemas.TestResponse)
async def create_full_test(
        test_data: schemas.TestCreate,
        db: Session = Depends(database.get_db),
        user_data=Depends(security.auth_handler.get_current_subject)
):
    # 1. Проверка прав (только препод)
    if user_data.get("role") != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can create tests")

    # 2. Создаем тест
    new_test = models.Test(
        title=test_data.title,
        teacher_id=int(user_data.get("sub"))
    )
    db.add(new_test)
    db.flush()  # Получаем ID теста перед добавлением вопросов

    # 3. Добавляем вопросы
    for q in test_data.questions:
        question = models.Question(
            test_id=new_test.id,
            text=q.text,
            correct_answer=q.correct_answer
        )
        db.add(question)

    db.commit()
    db.refresh(new_test)
    return new_test


@router.get("/{test_id}", response_model=schemas.TestResponse)
async def get_test(test_id: int, db: Session = Depends(database.get_db)):
    test = db.query(models.Test).filter(models.Test.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    return test


@router.post("/submit", response_model=schemas.TestResultResponse)
def submit_test(
        submission: schemas.TestSubmission,
        db: Session = Depends(database.get_db),
        user_data=Depends(security.auth_handler.get_current_subject)
):
    # 1. Ищем тест в базе
    test = db.query(models.Test).filter(models.Test.id == submission.test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Тест не найден")

    correct_count = 0
    total_questions = len(test.questions)

    if total_questions == 0:
        raise HTTPException(status_code=400, detail="В этом тесте нет вопросов")

    # 2. Проверяем ответы
    # Создаем словарь для быстрого поиска правильных ответов по ID вопроса
    questions_map = {q.id: q.correct_answer for q in test.questions}

    for user_answer in submission.answers:
        db_correct_answer = questions_map.get(user_answer.question_id)

        # Сверяем (приводим к нижнему регистру и убираем пробелы для точности)
        if db_correct_answer and user_answer.answer_text.strip().lower() == db_correct_answer.strip().lower():
            correct_count += 1

    # 3. Считаем процент
    percentage = (correct_count / total_questions) * 100

    return {
        "total_questions": total_questions,
        "correct_answers": correct_count,
        "score_percentage": round(percentage, 2)
    }