from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.core.database import get_db
from app.models.orm import EducationModule, QuizAttempt, User, UserLearningProgress
from app.schemas.education import ProgressUpdateRequest, QuizSubmissionRequest

router = APIRouter(prefix="/education", tags=["Security Awareness Center"])


def recalculate_awareness_score(db: Session, user: User) -> int:
    total_modules = max(1, db.query(EducationModule).count())
    completed_modules = (
        db.query(UserLearningProgress)
        .filter(UserLearningProgress.user_id == user.id, UserLearningProgress.status == "completed")
        .count()
    )
    checklist = (user.profile.safety_checklist if user.profile else {}) or {}
    checked_count = sum(1 for v in checklist.values() if v)
    checklist_total = max(1, len(checklist) or 6)

    # 65% weight from completed education modules/quizzes, 35% from safety checklist
    score = round((completed_modules / total_modules) * 65 + (checked_count / checklist_total) * 35)
    score = max(0, min(100, score))
    if user.profile:
        user.profile.awareness_score = score
    return score


@router.get("")
async def list_education_modules(
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    modules = db.query(EducationModule).order_by(EducationModule.order_index.asc()).all()
    progress_map = {}
    if current_user:
        progress_map = {
            p.module_id: p
            for p in db.query(UserLearningProgress).filter(UserLearningProgress.user_id == current_user.id).all()
        }

    return {
        "awareness_score": current_user.profile.awareness_score if current_user and current_user.profile else 0,
        "awareness_disclaimer": "Your Digital Safety Awareness Score tracks completed educational lessons and checklist items. It is an educational progress measure, not a guarantee against cyberattacks.",
        "modules": [
            {
                "id": m.id,
                "slug": m.slug,
                "category": m.category,
                "difficulty": m.difficulty,
                "title_en": m.title_en,
                "title_ta": m.title_ta,
                "summary_en": m.summary_en,
                "summary_ta": m.summary_ta,
                "content_en": m.content_en,
                "content_ta": m.content_ta,
                "estimated_minutes": m.estimated_minutes,
                "progress": {
                    "status": progress_map[m.id].status if m.id in progress_map else "not_started",
                    "progress_percent": progress_map[m.id].progress_percent if m.id in progress_map else 0,
                },
                "questions": [
                    {
                        "id": q.id,
                        "question_en": q.question_en,
                        "question_ta": q.question_ta,
                        "options_en": q.options_en,
                        "options_ta": q.options_ta,
                    }
                    for q in m.questions
                ],
            }
            for m in modules
        ],
    }


@router.post("/{slug}/progress")
async def update_module_progress(
    slug: str,
    payload: ProgressUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    mod = db.query(EducationModule).filter(EducationModule.slug == slug).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Education module not found.")

    prog = (
        db.query(UserLearningProgress)
        .filter(UserLearningProgress.user_id == current_user.id, UserLearningProgress.module_id == mod.id)
        .first()
    )
    if not prog:
        prog = UserLearningProgress(user_id=current_user.id, module_id=mod.id)
        db.add(prog)

    prog.status = payload.status
    prog.progress_percent = payload.progress_percent
    if payload.status == "completed":
        prog.progress_percent = 100
        prog.completed_at = datetime.now(timezone.utc)
    db.flush()
    new_score = recalculate_awareness_score(db, current_user)
    db.commit()
    return {"status": prog.status, "progress_percent": prog.progress_percent, "awareness_score": new_score}


@router.post("/{slug}/quiz")
async def submit_module_quiz(
    slug: str,
    payload: QuizSubmissionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    mod = db.query(EducationModule).filter(EducationModule.slug == slug).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Education module not found.")
    questions = mod.questions
    if not questions:
        raise HTTPException(status_code=400, detail="This module has no quiz questions.")
    if len(payload.answers) != len(questions):
        raise HTTPException(status_code=400, detail=f"Expected {len(questions)} answer(s).")

    correct_count = 0
    review = []
    for idx, q in enumerate(questions):
        chosen = payload.answers[idx]
        is_correct = chosen == q.correct_option_index
        if is_correct:
            correct_count += 1
        review.append({
            "question_id": q.id,
            "chosen_index": chosen,
            "correct_index": q.correct_option_index,
            "is_correct": is_correct,
            "explanation_en": q.explanation_en,
            "explanation_ta": q.explanation_ta,
        })

    score_percent = round((correct_count / len(questions)) * 100)
    passed = score_percent >= 50

    attempt = QuizAttempt(
        user_id=current_user.id,
        module_id=mod.id,
        score_percent=score_percent,
        answers=payload.answers,
        passed=passed,
    )
    db.add(attempt)

    if passed:
        prog = (
            db.query(UserLearningProgress)
            .filter(UserLearningProgress.user_id == current_user.id, UserLearningProgress.module_id == mod.id)
            .first()
        )
        if not prog:
            prog = UserLearningProgress(user_id=current_user.id, module_id=mod.id)
            db.add(prog)
        prog.status = "completed"
        prog.progress_percent = 100
        prog.completed_at = datetime.now(timezone.utc)

    db.flush()
    new_score = recalculate_awareness_score(db, current_user)
    db.commit()

    return {
        "module_slug": mod.slug,
        "score_percent": score_percent,
        "passed": passed,
        "awareness_score": new_score,
        "review": review,
    }
