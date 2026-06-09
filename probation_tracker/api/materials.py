from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import ProbationMaterial, EmployeeProbation
from ..schemas import ProbationMaterialCreate, ProbationMaterialResponse

router = APIRouter(prefix="/materials", tags=["转正材料管理"])


@router.post("/", response_model=ProbationMaterialResponse, status_code=status.HTTP_201_CREATED)
def create_material(material: ProbationMaterialCreate, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == material.probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {material.probation_id} 不存在"
        )
    
    db_material = ProbationMaterial(**material.model_dump())
    db.add(db_material)
    db.commit()
    db.refresh(db_material)
    return db_material


@router.get("/probation/{probation_id}", response_model=List[ProbationMaterialResponse])
def get_materials_by_probation(
    probation_id: int,
    material_type: str = None,
    is_approved: bool = None,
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
    
    query = db.query(ProbationMaterial).filter(
        ProbationMaterial.probation_id == probation_id
    )
    if material_type:
        query = query.filter(ProbationMaterial.material_type == material_type)
    if is_approved is not None:
        query = query.filter(ProbationMaterial.is_approved == is_approved)
    
    return query.order_by(ProbationMaterial.submit_date.desc()).all()


@router.get("/{material_id}", response_model=ProbationMaterialResponse)
def get_material(material_id: int, db: Session = Depends(get_db)):
    material = db.query(ProbationMaterial).filter(
        ProbationMaterial.id == material_id
    ).first()
    if not material:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"转正材料 {material_id} 不存在"
        )
    return material


@router.put("/{material_id}", response_model=ProbationMaterialResponse)
def update_material(
    material_id: int,
    material_update: ProbationMaterialCreate,
    db: Session = Depends(get_db)
):
    material = db.query(ProbationMaterial).filter(
        ProbationMaterial.id == material_id
    ).first()
    if not material:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"转正材料 {material_id} 不存在"
        )
    
    update_data = material_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(material, key, value)
    
    db.commit()
    db.refresh(material)
    return material


@router.delete("/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_material(material_id: int, db: Session = Depends(get_db)):
    material = db.query(ProbationMaterial).filter(
        ProbationMaterial.id == material_id
    ).first()
    if not material:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"转正材料 {material_id} 不存在"
        )
    
    db.delete(material)
    db.commit()
    return None


@router.post("/{material_id}/approve", response_model=ProbationMaterialResponse)
def approve_material(material_id: int, db: Session = Depends(get_db)):
    material = db.query(ProbationMaterial).filter(
        ProbationMaterial.id == material_id
    ).first()
    if not material:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"转正材料 {material_id} 不存在"
        )
    
    material.is_approved = True
    db.commit()
    db.refresh(material)
    return material
