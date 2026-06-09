from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import ProbationResult, EmployeeProbation
from ..schemas import ProbationResultCreate, ProbationResultResponse, ResultType

router = APIRouter(prefix="/results", tags=["试用期结果流转"])


@router.post("/", response_model=ProbationResultResponse, status_code=status.HTTP_201_CREATED)
def create_result(result: ProbationResultCreate, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == result.probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {result.probation_id} 不存在"
        )
    
    if result.result_type == ResultType.EXTENDED and not result.extended_days:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="延期必须指定延长期限"
        )
    
    db_result = ProbationResult(**result.model_dump())
    db.add(db_result)
    
    probation.status = result.result_type
    probation.final_result = result.result_type
    
    if result.result_type == ResultType.EXTENDED and result.new_end_date:
        probation.probation_end_date = result.new_end_date
    
    db.commit()
    db.refresh(db_result)
    db.refresh(probation)
    return db_result


@router.get("/probation/{probation_id}", response_model=List[ProbationResultResponse])
def get_results_by_probation(probation_id: int, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {probation_id} 不存在"
        )
    
    results = db.query(ProbationResult).filter(
        ProbationResult.probation_id == probation_id
    ).order_by(ProbationResult.decision_date.desc()).all()
    return results


@router.get("/{result_id}", response_model=ProbationResultResponse)
def get_result(result_id: int, db: Session = Depends(get_db)):
    result = db.query(ProbationResult).filter(ProbationResult.id == result_id).first()
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"结果记录 {result_id} 不存在"
        )
    return result


@router.post("/probation/{probation_id}/confirm", response_model=ProbationResultResponse)
def confirm_probation(
    probation_id: int,
    result: ProbationResultCreate,
    db: Session = Depends(get_db)
):
    result.result_type = ResultType.CONFIRMED
    return create_result(result, db)


@router.post("/probation/{probation_id}/extend", response_model=ProbationResultResponse)
def extend_probation(
    probation_id: int,
    result: ProbationResultCreate,
    db: Session = Depends(get_db)
):
    result.result_type = ResultType.EXTENDED
    return create_result(result, db)


@router.post("/probation/{probation_id}/terminate", response_model=ProbationResultResponse)
def terminate_probation(
    probation_id: int,
    result: ProbationResultCreate,
    db: Session = Depends(get_db)
):
    result.result_type = ResultType.TERMINATED
    return create_result(result, db)
