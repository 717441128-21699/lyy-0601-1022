from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date, timedelta

from ..database import get_db
from ..models import (
    EmployeeProbation,
    StageGoal,
    CommunicationRecord,
    Evaluation,
    ProbationResult,
)
from ..schemas import (
    ProbationSummaryResponse,
    ScoreTrendItem,
    RiskTag,
)
from ..config import settings

router = APIRouter(prefix="/summary", tags=["试用期摘要"])


@router.get("/employee/{employee_id}", response_model=ProbationSummaryResponse)
def get_employee_summary(employee_id: str, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.employee_id == employee_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"员工 {employee_id} 不存在试用档案"
        )
    
    return generate_probation_summary(probation.id, db)


@router.get("/probation/{probation_id}", response_model=ProbationSummaryResponse)
def get_probation_summary(probation_id: int, db: Session = Depends(get_db)):
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == probation_id
    ).first()
    if not probation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试用档案 {probation_id} 不存在"
        )
    
    return generate_probation_summary(probation_id, db)


def generate_probation_summary(probation_id: int, db: Session) -> ProbationSummaryResponse:
    probation = db.query(EmployeeProbation).filter(
        EmployeeProbation.id == probation_id
    ).first()
    
    today = date.today()
    days_remaining = (probation.probation_end_date - today).days
    
    stage_goals = db.query(StageGoal).filter(
        StageGoal.probation_id == probation_id
    ).order_by(StageGoal.stage_order).all()
    
    communications = db.query(CommunicationRecord).filter(
        CommunicationRecord.probation_id == probation_id
    ).order_by(CommunicationRecord.communication_date).all()
    
    evaluations = db.query(Evaluation).filter(
        Evaluation.probation_id == probation_id,
        Evaluation.is_submitted == True
    ).order_by(Evaluation.evaluation_date).all()
    
    results = db.query(ProbationResult).filter(
        ProbationResult.probation_id == probation_id
    ).order_by(ProbationResult.decision_date).all()
    
    key_milestones = []
    key_milestones.append({
        "type": "入职",
        "date": probation.hire_date,
        "description": "员工入职日期"
    })
    key_milestones.append({
        "type": "试用期开始",
        "date": probation.probation_start_date,
        "description": "试用期开始日期"
    })
    key_milestones.append({
        "type": "试用期结束",
        "date": probation.probation_end_date,
        "description": "试用期结束日期"
    })
    
    for goal in stage_goals:
        key_milestones.append({
            "type": "阶段目标",
            "stage": goal.stage_name,
            "start_date": goal.start_date,
            "end_date": goal.end_date,
            "status": goal.status,
            "completion_rate": goal.completion_rate,
            "description": goal.goal_description
        })
    
    for comm in communications:
        key_milestones.append({
            "type": "沟通记录",
            "date": comm.communication_date,
            "communicator": comm.communicator,
            "communication_type": comm.communication_type,
            "description": comm.content[:100]
        })
    
    for result in results:
        key_milestones.append({
            "type": "结果处理",
            "date": result.decision_date,
            "result_type": result.result_type,
            "decision_maker": result.decision_maker_name,
            "description": result.reason
        })
    
    score_trend = []
    for eval_item in evaluations:
        score_trend.append(ScoreTrendItem(
            stage=eval_item.stage or "整体",
            evaluation_type=eval_item.evaluation_type,
            score=eval_item.score,
            evaluation_date=eval_item.evaluation_date
        ))
    
    risk_tags = []
    
    if days_remaining < 0 and probation.status in ["ON_PROBATION", "EXTENDED"]:
        risk_tags.append(RiskTag(
            tag="试用期已逾期",
            level="high",
            description=f"试用期已于 {probation.probation_end_date} 到期，请尽快处理"
        ))
    elif days_remaining <= settings.REMIND_DAYS_BEFORE_EXPIRY and probation.status in ["ON_PROBATION", "EXTENDED"]:
        risk_tags.append(RiskTag(
            tag="试用期即将到期",
            level="medium",
            description=f"试用期还有 {days_remaining} 天到期，请及时处理"
        ))
    
    mentor_evals = [e for e in evaluations if e.evaluation_type == "MENTOR"]
    manager_evals = [e for e in evaluations if e.evaluation_type == "MANAGER"]
    self_evals = [e for e in evaluations if e.evaluation_type == "SELF"]
    
    if not mentor_evals:
        risk_tags.append(RiskTag(
            tag="缺少导师评价",
            level="medium",
            description="尚未提交导师评价"
        ))
    if not manager_evals:
        risk_tags.append(RiskTag(
            tag="缺少经理评价",
            level="medium",
            description="尚未提交直属经理评价"
        ))
    if not self_evals:
        risk_tags.append(RiskTag(
            tag="缺少员工自评",
            level="low",
            description="尚未提交员工自评"
        ))
    
    for eval_item in evaluations:
        if eval_item.score < settings.ABNORMAL_SCORE_THRESHOLD:
            risk_tags.append(RiskTag(
                tag="评分异常",
                level="high",
                description=f"{eval_item.evaluator_name} 的{eval_item.evaluation_type}评分为 {eval_item.score}，低于阈值 {settings.ABNORMAL_SCORE_THRESHOLD}"
            ))
    
    incomplete_goals = [g for g in stage_goals if g.status != "COMPLETED"]
    if incomplete_goals and today > max(g.end_date for g in incomplete_goals):
        risk_tags.append(RiskTag(
            tag="阶段目标逾期",
            level="medium",
            description=f"有 {len(incomplete_goals)} 个阶段目标尚未完成且已逾期"
        ))
    
    processing_records = []
    for result in results:
        processing_records.append({
            "result_type": result.result_type,
            "decision_date": result.decision_date,
            "decision_maker": result.decision_maker_name,
            "reason": result.reason,
            "extended_days": result.extended_days,
            "new_end_date": result.new_end_date,
            "effective_date": result.effective_date
        })
    
    for comm in communications:
        processing_records.append({
            "type": "沟通记录",
            "date": comm.communication_date,
            "communicator": comm.communicator,
            "communication_type": comm.communication_type,
            "content": comm.content,
            "action_items": comm.action_items
        })
    
    overall_score = None
    if evaluations:
        scores = [e.score for e in evaluations]
        overall_score = sum(scores) / len(scores)
    
    completed_goals = [g for g in stage_goals if g.status == "COMPLETED"]
    
    return ProbationSummaryResponse(
        employee_id=probation.employee_id,
        employee_name=probation.employee_name,
        department=probation.department,
        position=probation.position,
        probation_start_date=probation.probation_start_date,
        probation_end_date=probation.probation_end_date,
        current_status=probation.status,
        days_remaining=days_remaining,
        overall_score=round(overall_score, 2) if overall_score else None,
        key_milestones=key_milestones,
        score_trend=score_trend,
        risk_tags=risk_tags,
        processing_records=processing_records,
        total_communications=len(communications),
        completed_goals=len(completed_goals),
        total_goals=len(stage_goals)
    )
