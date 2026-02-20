from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, database, security

router = APIRouter(prefix="/tests", tags=["Tests"])


@router.post("/create", response_model=schemas.TestResponse)
async def create_full_test(
        test_data: schemas.TestCreate,
        db: Session = Depends(database.get_db),
        user_data: dict = Depends(security.get_current_user)
):
    if user_data.get("role") != "teacher":
        raise HTTPException(status_code=403, detail="Только учителя могут создавать тесты")

    new_test = models.Test(
        title=test_data.title,
        teacher_id=int(user_data.get("sub"))
    )
    db.add(new_test)
    db.flush()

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
async def get_test(
        test_id: int,
        db: Session = Depends(database.get_db),
        user_data: dict = Depends(security.get_current_user)
):
    test = db.query(models.Test).filter(models.Test.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Тест не найден")
    return test


@router.post("/{test_id}/submit", response_model=schemas.TestResultResponse)
def submit_test(
        test_id: int,
        submission: schemas.TestSubmission,
        db: Session = Depends(database.get_db),
        user_data: dict = Depends(security.get_current_user)
):
    test = db.query(models.Test).filter(models.Test.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Тест не найден")

    total_questions = len(test.questions)
    if total_questions == 0:
        raise HTTPException(status_code=400, detail="В этом тесте нет вопросов")

    questions_map = {q.id: q.correct_answer for q in test.questions}

    correct_count = 0
    for user_answer in submission.answers:
        db_correct_answer = questions_map.get(user_answer.question_id)
        if db_correct_answer is None:
            continue
        if user_answer.answer_text.strip().lower() == db_correct_answer.strip().lower():
            correct_count += 1

    percentage = (correct_count / total_questions) * 100

    return {
        "total_questions": total_questions,
        "correct_answers": correct_count,
        "score_percentage": round(percentage, 2)
    }
