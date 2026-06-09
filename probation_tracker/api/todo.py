from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, timedelta

from ..database import get_db
from ..models import EmployeeProbation, Evaluation
from ..schemas import (
    EmployeeProbationResponse,
    ReminderResponse,
    TodoQueryParams,
)
from ..config import settings

router = APIRouter(prefix="/todo", tags=["待办与提醒"])


@router.get("/filter", response_model=List[EmployeeProbationResponse])
def filter_todos(
    employee_id: Optional[str] = None,
    department: Optional[str] = None,
    days_before_expiry: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(EmployeeProbation)
    
    if employee_id:
        query = query.filter(EmployeeProbation.employee_id == employee_id)
    if department:
        query = query.filter(EmployeeProbation.department == department)
    if status:
        query = query.filter(EmployeeProbation.status == status)
    if days_before_expiry is not None:
        target_date = date.today() + timedelta(days=days_before_expiry)
        query = query.filter(
            EmployeeProbation.probation_end_date <= target_date,
            EmployeeProbation.status.in_(["ON_PROBATION", "EXTENDED"])
        )
    
    return query.order_by(EmployeeProbation.probation_end_date).all()


@router.get("/reminders", response_model=ReminderResponse)
def get_reminders(db: Session = Depends(get_db)):
    today = date.today()
    remind_date = today + timedelta(days=settings.REMIND_DAYS_BEFORE_EXPIRY)
    
    expiring_soon = db.query(EmployeeProbation).filter(
        EmployeeProbation.probation_end_date <= remind_date,
        EmployeeProbation.probation_end_date >= today,
        EmployeeProbation.status.in_(["ON_PROBATION", "EXTENDED"])
    ).order_by(EmployeeProbation.probation_end_date).all()
    
    pending_evaluation = db.query(EmployeeProbation).filter(
        EmployeeProbation.status.in_(["ON_PROBATION", "EXTENDED"])
    ).all()
    
    pending_list = []
    for probation in pending_evaluation:
        evaluations = db.query(Evaluation).filter(
            Evaluation.probation_id == probation.id,
            Evaluation.is_submitted == False
        ).all()
        if evaluations:
            pending_list.append(probation)
    
    abnormal_scores = db.query(Evaluation).filter(
        Evaluation.score < settings.ABNORMAL_SCORE_THRESHOLD,
        Evaluation.is_submitted == True
    ).all()
    
    abnormal_list = []
    for eval_item in abnormal_scores:
        probation = db.query(EmployeeProbation).filter(
            EmployeeProbation.id == eval_item.probation_id
        ).first()
        if probation:
            abnormal_list.append({
                "employee_id": probation.employee_id,
                "employee_name": probation.employee_name,
                "department": probation.department,
                "evaluation_type": eval_item.evaluation_type,
                "score": eval_item.score,
                "evaluation_date": eval_item.evaluation_date,
                "evaluator_name": eval_item.evaluator_name
            })
    
    return ReminderResponse(
        expiring_soon=expiring_soon,
        pending_evaluation=pending_list,
        abnormal_score=abnormal_list
    )


@router.get("/expiring-soon", response_model=List[EmployeeProbationResponse])
def get_expiring_soon(
    days: int = Query(settings.REMIND_DAYS_BEFORE_EXPIRY, ge=1),
    db: Session = Depends(get_db)
):
    today = date.today()
    target_date = today + timedelta(days=days)
    
    return db.query(EmployeeProbation).filter(
        EmployeeProbation.probation_end_date <= target_date,
        EmployeeProbation.probation_end_date >= today,
        EmployeeProbation.status.in_(["ON_PROBATION", "EXTENDED"])
    ).order_by(EmployeeProbation.probation_end_date).all()


@router.get("/pending-evaluation", response_model=List[EmployeeProbationResponse])
def get_pending_evaluation(db: Session = Depends(get_db)):
    probations = db.query(EmployeeProbation).filter(
        EmployeeProbation.status.in_(["ON_PROBATION", "EXTENDED"])
    ).all()
    
    pending_list = []
    for probation in probations:
        evaluations = db.query(Evaluation).filter(
            Evaluation.probation_id == probation.id,
            Evaluation.is_submitted == False
        ).all()
        if evaluations:
            pending_list.append(probation)
    
    return pending_list


@router.get("/abnormal-score")
def get_abnormal_score(
    threshold: float = Query(60.0, ge=0, le=100),
    db: Session = Depends(get_db)
):
    abnormal_evals = db.query(Evaluation).filter(
        Evaluation.score < threshold,
        Evaluation.is_submitted == True
    ).all()
    
    result = []
    for eval_item in abnormal_evals:
        probation = db.query(EmployeeProbation).filter(
            EmployeeProbation.id == eval_item.probation_id
        ).first()
        if probation:
            result.append({
                "employee_id": probation.employee_id,
                "employee_name": probation.employee_name,
                "department": probation.department,
                "position": probation.position,
                "evaluation_type": eval_item.evaluation_type,
                "score": eval_item.score,
                "evaluation_date": eval_item.evaluation_date,
                "evaluator_name": eval_item.evaluator_name,
                "comments": eval_item.comments
            })
    
    return result
