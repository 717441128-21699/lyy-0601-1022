from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import Evaluation, EmployeeProbation
from ..schemas import EvaluationCreate, EvaluationResponse, EvaluationType

router = APIRouter(prefix="/evaluations", tags=["评价管理"])


@router.post("/", response_model=EvaluationResponse, status_code=status.HTTP_201_CREATED)
def create_evaluation(evaluation: EvaluationCreate, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == evaluation.probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {evaluation.probation_id} 不存在"
        )
    
    db_evaluation = Evaluation(**evaluation.model_dump())
    db.add(db_evaluation)
    db.commit()
    db.refresh(db_evaluation)
    return db_evaluation


@router.get("/probation/{probation_id}", response_model=List[EvaluationResponse])
def get_evaluations_by_probation(
    probation_id: int,
    evaluation_type: str = None,
    is_submitted: bool = None,
    db: Session = Depends(get_db)
):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {probation_id} 不存在"
        )
    
    query = db.query(Evaluation).filter(Evaluation.probation_id == probation_id)
    if evaluation_type:
        query = query.filter(Evaluation.evaluation_type == evaluation_type)
    if is_submitted is not None:
        query = query.filter(Evaluation.is_submitted == is_submitted)
    
    return query.order_by(Evaluation.evaluation_date.desc()).all()


@router.get("/{evaluation_id}", response_model=EvaluationResponse)
def get_evaluation(evaluation_id: int, db: Session = Depends(get_db)):
    evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"评价 {evaluation_id} 不存在"
        )
    return evaluation


@router.put("/{evaluation_id}", response_model=EvaluationResponse)
def update_evaluation(
    evaluation_id: int,
    evaluation_update: EvaluationCreate,
    db: Session = Depends(get_db)
):
    evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"评价 {evaluation_id} 不存在"
        )
    
    update_data = evaluation_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(evaluation, key, value)
    
    db.commit()
    db.refresh(evaluation)
    return evaluation


@router.delete("/{evaluation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_evaluation(evaluation_id: int, db: Session = Depends(get_db)):
    evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"评价 {evaluation_id} 不存在"
        )
    
    db.delete(evaluation)
    db.commit()
    return None


@router.post("/{evaluation_id}/submit", response_model=EvaluationResponse)
def submit_evaluation(evaluation_id: int, db: Session = Depends(get_db)):
    evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"评价 {evaluation_id} 不存在"
        )
    
    evaluation.is_submitted = True
    db.commit()
    db.refresh(evaluation)
    return evaluation


@router.post("/probation/{probation_id}/mentor", response_model=EvaluationResponse)
def submit_mentor_evaluation(
    probation_id: int,
    evaluation: EvaluationCreate,
    db: Session = Depends(get_db)
):
    evaluation.evaluation_type = EvaluationType.MENTOR
    return create_evaluation(evaluation, db)


@router.post("/probation/{probation_id}/manager", response_model=EvaluationResponse)
def submit_manager_evaluation(
    probation_id: int,
    evaluation: EvaluationCreate,
    db: Session = Depends(get_db)
):
    evaluation.evaluation_type = EvaluationType.MANAGER
    return create_evaluation(evaluation, db)


@router.post("/probation/{probation_id}/self", response_model=EvaluationResponse)
def submit_self_evaluation(
    probation_id: int,
    evaluation: EvaluationCreate,
    db: Session = Depends(get_db)
):
    evaluation.evaluation_type = EvaluationType.SELF
    return create_evaluation(evaluation, db)
