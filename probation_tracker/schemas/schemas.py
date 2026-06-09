from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date, datetime
from enum import Enum


class ProbationStatus(str, Enum):
    ON_PROBATION = "ON_PROBATION"
    EXTENDED = "EXTENDED"
    COMPLETED = "COMPLETED"
    TERMINATED = "TERMINATED"


class ResultType(str, Enum):
    CONFIRMED = "CONFIRMED"
    EXTENDED = "EXTENDED"
    TERMINATED = "TERMINATED"


class EvaluationType(str, Enum):
    MENTOR = "MENTOR"
    MANAGER = "MANAGER"
    SELF = "SELF"


class StageStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class EmployeeProbationCreate(BaseModel):
    employee_id: str
    employee_name: str
    department: str
    position: str
    hire_date: date
    probation_start_date: date
    probation_end_date: date
    probation_days: int = 90
    mentor_id: Optional[str] = None


class EmployeeProbationUpdate(BaseModel):
    employee_name: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None
    hire_date: Optional[date] = None
    probation_start_date: Optional[date] = None
    probation_end_date: Optional[date] = None
    probation_days: Optional[int] = None
    status: Optional[ProbationStatus] = None
    final_result: Optional[str] = None


class EmployeeProbationResponse(BaseModel):
    id: int
    employee_id: str
    employee_name: str
    department: str
    position: str
    hire_date: date
    probation_start_date: date
    probation_end_date: date
    probation_days: int
    mentor_id: Optional[str] = None
    status: str
    final_result: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MentorCreate(BaseModel):
    mentor_id: str
    mentor_name: str
    department: str
    position: str
    is_active: bool = True


class MentorResponse(BaseModel):
    id: int
    mentor_id: str
    mentor_name: str
    department: str
    position: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MentorBindRequest(BaseModel):
    mentor_id: str


class StageGoalCreate(BaseModel):
    probation_id: int
    stage_name: str
    stage_order: int
    goal_description: str
    success_criteria: Optional[str] = None
    start_date: date
    end_date: date
    status: StageStatus = StageStatus.PENDING
    completion_rate: float = 0.0


class StageGoalUpdate(BaseModel):
    stage_name: Optional[str] = None
    stage_order: Optional[int] = None
    goal_description: Optional[str] = None
    success_criteria: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[StageStatus] = None
    completion_rate: Optional[float] = None


class StageGoalResponse(BaseModel):
    id: int
    probation_id: int
    stage_name: str
    stage_order: int
    goal_description: str
    success_criteria: Optional[str] = None
    start_date: date
    end_date: date
    status: str
    completion_rate: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CommunicationRecordCreate(BaseModel):
    probation_id: int
    communication_date: date
    communicator: str
    communication_type: str
    content: str
    action_items: Optional[str] = None


class CommunicationRecordResponse(BaseModel):
    id: int
    probation_id: int
    communication_date: date
    communicator: str
    communication_type: str
    content: str
    action_items: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EvaluationCreate(BaseModel):
    probation_id: int
    evaluation_type: EvaluationType
    stage: Optional[str] = None
    evaluator_id: str
    evaluator_name: str
    score: float = Field(..., ge=0, le=100)
    comments: Optional[str] = None
    strengths: Optional[str] = None
    improvements: Optional[str] = None
    evaluation_date: date
    is_submitted: bool = True


class EvaluationResponse(BaseModel):
    id: int
    probation_id: int
    evaluation_type: str
    stage: Optional[str] = None
    evaluator_id: str
    evaluator_name: str
    score: float
    comments: Optional[str] = None
    strengths: Optional[str] = None
    improvements: Optional[str] = None
    evaluation_date: date
    is_submitted: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProbationMaterialCreate(BaseModel):
    probation_id: int
    material_type: str
    material_name: str
    file_path: Optional[str] = None
    submitter_id: str
    submitter_name: str
    submit_date: date
    is_approved: bool = False


class ProbationMaterialResponse(BaseModel):
    id: int
    probation_id: int
    material_type: str
    material_name: str
    file_path: Optional[str] = None
    submitter_id: str
    submitter_name: str
    submit_date: date
    is_approved: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProbationResultCreate(BaseModel):
    probation_id: int
    result_type: ResultType
    decision_date: date
    decision_maker_id: str
    decision_maker_name: str
    reason: Optional[str] = None
    extended_days: Optional[int] = None
    new_end_date: Optional[date] = None
    effective_date: date


class ProbationResultResponse(BaseModel):
    id: int
    probation_id: int
    result_type: str
    decision_date: date
    decision_maker_id: str
    decision_maker_name: str
    reason: Optional[str] = None
    extended_days: Optional[int] = None
    new_end_date: Optional[date] = None
    effective_date: date
    created_at: datetime

    class Config:
        from_attributes = True


class TodoQueryParams(BaseModel):
    employee_id: Optional[str] = None
    department: Optional[str] = None
    days_before_expiry: Optional[int] = None
    status: Optional[str] = None


class ReminderResponse(BaseModel):
    expiring_soon: List[EmployeeProbationResponse] = []
    pending_evaluation: List[EmployeeProbationResponse] = []
    abnormal_score: List[dict] = []


class ScoreTrendItem(BaseModel):
    stage: str
    evaluation_type: str
    score: float
    evaluation_date: date


class RiskTag(BaseModel):
    tag: str
    level: str
    description: str


class ProbationSummaryResponse(BaseModel):
    employee_id: str
    employee_name: str
    department: str
    position: str
    probation_start_date: date
    probation_end_date: date
    current_status: str
    days_remaining: int
    overall_score: Optional[float] = None
    key_milestones: List[dict]
    score_trend: List[ScoreTrendItem]
    risk_tags: List[RiskTag]
    processing_records: List[dict]
    total_communications: int
    completed_goals: int
    total_goals: int
