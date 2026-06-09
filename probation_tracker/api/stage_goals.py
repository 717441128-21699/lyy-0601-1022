from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import StageGoal, EmployeeProbation
from ..schemas import StageGoalCreate, StageGoalUpdate, StageGoalResponse

router = APIRouter(prefix="/stage-goals", tags=["阶段目标管理"])


@router.post("/", response_model=StageGoalResponse, status_code=status.HTTP_201_CREATED)
def create_stage_goal(goal: StageGoalCreate, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == goal.probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {goal.probation_id} 不存在"
        )
    
    db_goal = StageGoal(**goal.model_dump())
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal


@router.get("/probation/{probation_id}", response_model=List[StageGoalResponse])
def get_goals_by_probation(probation_id: int, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {probation_id} 不存在"
        )
    
    goals = db.query(StageGoal).filter(
        StageGoal.probation_id == probation_id
    ).order_by(StageGoal.stage_order).all()
    return goals


@router.get("/{goal_id}", response_model=StageGoalResponse)
def get_stage_goal(goal_id: int, db: Session = Depends(get_db)):
    goal = db.query(StageGoal).filter(StageGoal.id == goal_id).first()
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"阶段目标 {goal_id} 不存在"
        )
    return goal


@router.put("/{goal_id}", response_model=StageGoalResponse)
def update_stage_goal(
    goal_id: int,
    goal_update: StageGoalUpdate,
    db: Session = Depends(get_db)
):
    goal = db.query(StageGoal).filter(StageGoal.id == goal_id).first()
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"阶段目标 {goal_id} 不存在"
        )
    
    update_data = goal_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(goal, key, value)
    
    db.commit()
    db.refresh(goal)
    return goal


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_stage_goal(goal_id: int, db: Session = Depends(get_db)):
    goal = db.query(StageGoal).filter(StageGoal.id == goal_id).first()
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"阶段目标 {goal_id} 不存在"
        )
    
    db.delete(goal)
    db.commit()
    return None


@router.post("/{goal_id}/complete", response_model=StageGoalResponse)
def complete_stage_goal(goal_id: int, db: Session = Depends(get_db)):
    goal = db.query(StageGoal).filter(StageGoal.id == goal_id).first()
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"阶段目标 {goal_id} 不存在"
        )
    
    goal.status = "COMPLETED"
    goal.completion_rate = 100.0
    db.commit()
    db.refresh(goal)
    return goal
