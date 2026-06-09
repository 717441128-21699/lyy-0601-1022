from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, timedelta

from ..database import get_db
from ..models import EmployeeProbation
from ..schemas import (
    EmployeeProbationCreate,
    EmployeeProbationUpdate,
    EmployeeProbationResponse,
    MentorBindRequest,
    ProbationStatus,
)

router = APIRouter(prefix="/probation", tags=["试用档案管理"])


@router.post("/", response_model=EmployeeProbationResponse, status_code=status.HTTP_201_CREATED)
def create_probation(probation: EmployeeProbationCreate, db: Session = Depends(get_db)):
    existing = db.query(EmployeeProbation).filter(
        EmployeeProbation.employee_id == probation.employee_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"员工 {probation.employee_id} 已存在试用档案"
        )
    
    db_probation = EmployeeProbation(**probation.model_dump())
    db.add(db_probation)
    db.commit()
    db.refresh(db_probation)
    return db_probation


@router.get("/", response_model=List[EmployeeProbationResponse])
def get_probations(
    employee_id: Optional[str] = None,
    department: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(EmployeeProbation)
    
    if employee_id:
        query = query.filter(EmployeeProbation.employee_id == employee_id)
    if department:
        query = query.filter(EmployeeProbation.department == department)
    if status:
        query = query.filter(EmployeeProbation.status == status)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{probation_id}", response_model=EmployeeProbationResponse)
def get_probation(probation_id: int, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {probation_id} 不存在"
        )
    return probation


@router.get("/employee/{employee_id}", response_model=EmployeeProbationResponse)
def get_probation_by_employee(employee_id: str, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.employee_id == employee_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"员工 {employee_id} 不存在试用档案"
        )
    return probation


@router.put("/{probation_id}", response_model=EmployeeProbationResponse)
def update_probation(
    probation_id: int,
    probation_update: EmployeeProbationUpdate,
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
    
    update_data = probation_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(probation, key, value)
    
    db.commit()
    db.refresh(probation)
    return probation


@router.delete("/{probation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_probation(probation_id: int, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {probation_id} 不存在"
        )
    
    db.delete(probation)
    db.commit()
    return None


@router.post("/{probation_id}/bind-mentor", response_model=EmployeeProbationResponse)
def bind_mentor(
    probation_id: int,
    bind_request: MentorBindRequest,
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
    
    probation.mentor_id = bind_request.mentor_id
    db.commit()
    db.refresh(probation)
    return probation
