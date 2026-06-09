from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..database import Base


class EmployeeProbation(Base):
    __tablename__ = "employee_probation"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String, unique=True, index=True, nullable=False)
    employee_name = Column(String, nullable=False)
    department = Column(String, nullable=False)
    position = Column(String, nullable=False)
    hire_date = Column(Date, nullable=False)
    probation_start_date = Column(Date, nullable=False)
    probation_end_date = Column(Date, nullable=False)
    probation_days = Column(Integer, nullable=False, default=90)
    mentor_id = Column(String, ForeignKey("mentor.mentor_id"), nullable=True)
    status = Column(String, default="ON_PROBATION")
    final_result = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    mentor = relationship("Mentor", back_populates="probations")
    stage_goals = relationship("StageGoal", back_populates="probation", cascade="all, delete-orphan")
    communication_records = relationship("CommunicationRecord", back_populates="probation", cascade="all, delete-orphan")
    evaluations = relationship("Evaluation", back_populates="probation", cascade="all, delete-orphan")
    probation_materials = relationship("ProbationMaterial", back_populates="probation", cascade="all, delete-orphan")
    results = relationship("ProbationResult", back_populates="probation", cascade="all, delete-orphan")


class Mentor(Base):
    __tablename__ = "mentor"

    id = Column(Integer, primary_key=True, index=True)
    mentor_id = Column(String, unique=True, index=True, nullable=False)
    mentor_name = Column(String, nullable=False)
    department = Column(String, nullable=False)
    position = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

    probations = relationship("EmployeeProbation", back_populates="mentor")


class StageGoal(Base):
    __tablename__ = "stage_goal"

    id = Column(Integer, primary_key=True, index=True)
    probation_id = Column(Integer, ForeignKey("employee_probation.id"), nullable=False)
    stage_name = Column(String, nullable=False)
    stage_order = Column(Integer, nullable=False)
    goal_description = Column(Text, nullable=False)
    success_criteria = Column(Text, nullable=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String, default="PENDING")
    completion_rate = Column(Float, default=0.0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    probation = relationship("EmployeeProbation", back_populates="stage_goals")


class CommunicationRecord(Base):
    __tablename__ = "communication_record"

    id = Column(Integer, primary_key=True, index=True)
    probation_id = Column(Integer, ForeignKey("employee_probation.id"), nullable=False)
    communication_date = Column(Date, nullable=False)
    communicator = Column(String, nullable=False)
    communication_type = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    action_items = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    probation = relationship("EmployeeProbation", back_populates="communication_records")


class Evaluation(Base):
    __tablename__ = "evaluation"

    id = Column(Integer, primary_key=True, index=True)
    probation_id = Column(Integer, ForeignKey("employee_probation.id"), nullable=False)
    evaluation_type = Column(String, nullable=False)
    stage = Column(String, nullable=True)
    evaluator_id = Column(String, nullable=False)
    evaluator_name = Column(String, nullable=False)
    score = Column(Float, nullable=False)
    comments = Column(Text, nullable=True)
    strengths = Column(Text, nullable=True)
    improvements = Column(Text, nullable=True)
    evaluation_date = Column(Date, nullable=False)
    is_submitted = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    probation = relationship("EmployeeProbation", back_populates="evaluations")


class ProbationMaterial(Base):
    __tablename__ = "probation_material"

    id = Column(Integer, primary_key=True, index=True)
    probation_id = Column(Integer, ForeignKey("employee_probation.id"), nullable=False)
    material_type = Column(String, nullable=False)
    material_name = Column(String, nullable=False)
    file_path = Column(String, nullable=True)
    submitter_id = Column(String, nullable=False)
    submitter_name = Column(String, nullable=False)
    submit_date = Column(Date, nullable=False)
    is_approved = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    probation = relationship("EmployeeProbation", back_populates="probation_materials")


class ProbationResult(Base):
    __tablename__ = "probation_result"

    id = Column(Integer, primary_key=True, index=True)
    probation_id = Column(Integer, ForeignKey("employee_probation.id"), nullable=False)
    result_type = Column(String, nullable=False)
    decision_date = Column(Date, nullable=False)
    decision_maker_id = Column(String, nullable=False)
    decision_maker_name = Column(String, nullable=False)
    reason = Column(Text, nullable=True)
    extended_days = Column(Integer, nullable=True)
    new_end_date = Column(Date, nullable=True)
    effective_date = Column(Date, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    probation = relationship("EmployeeProbation", back_populates="results")
