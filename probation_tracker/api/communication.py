from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import CommunicationRecord, EmployeeProbation
from ..schemas import CommunicationRecordCreate, CommunicationRecordResponse

router = APIRouter(prefix="/communications", tags=["沟通记录管理"])


@router.post("/", response_model=CommunicationRecordResponse, status_code=status.HTTP_201_CREATED)
def create_communication(record: CommunicationRecordCreate, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == record.probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {record.probation_id} 不存在"
        )
    
    db_record = CommunicationRecord(**record.model_dump())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.get("/probation/{probation_id}", response_model=List[CommunicationRecordResponse])
def get_communications_by_probation(
    probation_id: int,
    communication_type: str = None,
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
    
    query = db.query(CommunicationRecord).filter(
        CommunicationRecord.probation_id == probation_id
    )
    if communication_type:
        query = query.filter(CommunicationRecord.communication_type == communication_type)
    
    return query.order_by(CommunicationRecord.communication_date.desc()).all()


@router.get("/{record_id}", response_model=CommunicationRecordResponse)
def get_communication(record_id: int, db: Session = Depends(get_db)):
    record = db.query(CommunicationRecord).filter(
        CommunicationRecord.id == record_id
    ).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"沟通记录 {record_id} 不存在"
        )
    return record


@router.put("/{record_id}", response_model=CommunicationRecordResponse)
def update_communication(
    record_id: int,
    record_update: CommunicationRecordCreate,
    db: Session = Depends(get_db)
):
    record = db.query(CommunicationRecord).filter(
        CommunicationRecord.id == record_id
    ).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"沟通记录 {record_id} 不存在"
        )
    
    update_data = record_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(record, key, value)
    
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_communication(record_id: int, db: Session = Depends(get_db)):
    record = db.query(CommunicationRecord).filter(
        CommunicationRecord.id == record_id
    ).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"沟通记录 {record_id} 不存在"
        )
    
    db.delete(record)
    db.commit()
    return None
