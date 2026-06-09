from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import Mentor
from ..schemas import MentorCreate, MentorResponse

router = APIRouter(prefix="/mentors", tags=["导师管理"])


@router.post("/", response_model=MentorResponse, status_code=status.HTTP_201_CREATED)
def create_mentor(mentor: MentorCreate, db: Session = Depends(get_db)):
    existing = db.query(Mentor).filter(Mentor.mentor_id == mentor.mentor_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"导师 {mentor.mentor_id} 已存在"
        )
    
    db_mentor = Mentor(**mentor.model_dump())
    db.add(db_mentor)
    db.commit()
    db.refresh(db_mentor)
    return db_mentor


@router.get("/", response_model=List[MentorResponse])
def get_mentors(
    department: str = None,
    is_active: bool = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(Mentor)
    if department:
        query = query.filter(Mentor.department == department)
    if is_active is not None:
        query = query.filter(Mentor.is_active == is_active)
    return query.offset(skip).limit(limit).all()


@router.get("/{mentor_id}", response_model=MentorResponse)
def get_mentor(mentor_id: str, db: Session = Depends(get_db)):
    mentor = db.query(Mentor).filter(Mentor.mentor_id == mentor_id).first()
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"导师 {mentor_id} 不存在"
        )
    return mentor


@router.put("/{mentor_id}", response_model=MentorResponse)
def update_mentor(
    mentor_id: str,
    mentor_update: MentorCreate,
    db: Session = Depends(get_db)
):
    mentor = db.query(Mentor).filter(Mentor.mentor_id == mentor_id).first()
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"导师 {mentor_id} 不存在"
        )
    
    update_data = mentor_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(mentor, key, value)
    
    db.commit()
    db.refresh(mentor)
    return mentor


@router.delete("/{mentor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mentor(mentor_id: str, db: Session = Depends(get_db)):
    mentor = db.query(Mentor).filter(Mentor.mentor_id == mentor_id).first()
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"导师 {mentor_id} 不存在"
        )
    
    mentor.is_active = False
    db.commit()
    return None
