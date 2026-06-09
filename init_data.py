from datetime import date, timedelta
from sqlalchemy.orm import Session

from probation_tracker.database import SessionLocal, engine, Base
from probation_tracker.models import (
    EmployeeProbation,
    Mentor,
    StageGoal,
    CommunicationRecord,
    Evaluation,
    ProbationMaterial,
)
from probation_tracker.schemas import ResultType


def init_demo_data():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        print("开始初始化演示数据...")
        
        today = date.today()
        
        mentor1 = Mentor(
            mentor_id="M001",
            mentor_name="张导师",
            department="技术部",
            position="高级工程师",
            is_active=True
        )
        mentor2 = Mentor(
            mentor_id="M002",
            mentor_name="李导师",
            department="产品部",
            position="资深产品经理",
            is_active=True
        )
        db.add_all([mentor1, mentor2])
        db.commit()
        print("已创建导师数据")
        
        employee1 = EmployeeProbation(
            employee_id="E001",
            employee_name="新员工A",
            department="技术部",
            position="初级开发工程师",
            hire_date=today - timedelta(days=60),
            probation_start_date=today - timedelta(days=60),
            probation_end_date=today + timedelta(days=30),
            probation_days=90,
            mentor_id="M001",
            status="ON_PROBATION",
            final_result=None
        )
        employee2 = EmployeeProbation(
            employee_id="E002",
            employee_name="新员工B",
            department="产品部",
            position="产品专员",
            hire_date=today - timedelta(days=80),
            probation_start_date=today - timedelta(days=80),
            probation_end_date=today + timedelta(days=10),
            probation_days=90,
            mentor_id="M002",
            status="ON_PROBATION",
            final_result=None
        )
        employee3 = EmployeeProbation(
            employee_id="E003",
            employee_name="新员工C",
            department="技术部",
            position="测试工程师",
            hire_date=today - timedelta(days=30),
            probation_start_date=today - timedelta(days=30),
            probation_end_date=today + timedelta(days=60),
            probation_days=90,
            mentor_id=None,
            status="ON_PROBATION",
            final_result=None
        )
        db.add_all([employee1, employee2, employee3])
        db.commit()
        print("已创建员工试用档案数据")
        
        goals1_1 = StageGoal(
            probation_id=1,
            stage_name="入职适应期",
            stage_order=1,
            goal_description="熟悉公司文化、规章制度和团队成员",
            success_criteria="完成入职培训，通过规章制度考试",
            start_date=today - timedelta(days=60),
            end_date=today - timedelta(days=40),
            status="COMPLETED",
            completion_rate=100.0
        )
        goals1_2 = StageGoal(
            probation_id=1,
            stage_name="技能学习期",
            stage_order=2,
            goal_description="掌握项目技术栈和开发流程",
            success_criteria="独立完成2个小型功能开发",
            start_date=today - timedelta(days=39),
            end_date=today - timedelta(days=10),
            status="COMPLETED",
            completion_rate=100.0
        )
        goals1_3 = StageGoal(
            probation_id=1,
            stage_name="独立贡献期",
            stage_order=3,
            goal_description="独立承担模块开发任务",
            success_criteria="按时交付负责的模块，代码质量达标",
            start_date=today - timedelta(days=9),
            end_date=today + timedelta(days=30),
            status="IN_PROGRESS",
            completion_rate=50.0
        )
        db.add_all([goals1_1, goals1_2, goals1_3])
        db.commit()
        print("已创建阶段目标数据")
        
        comm1 = CommunicationRecord(
            probation_id=1,
            communication_date=today - timedelta(days=50),
            communicator="张导师",
            communication_type="一对一沟通",
            content="了解员工入职适应情况，解答疑问",
            action_items="完成入职培训课程"
        )
        comm2 = CommunicationRecord(
            probation_id=1,
            communication_date=today - timedelta(days=25),
            communicator="张导师",
            communication_type="中期回顾",
            content="回顾前两个月工作表现，指出改进方向",
            action_items="提升代码质量，加强沟通主动性"
        )
        db.add_all([comm1, comm2])
        db.commit()
        print("已创建沟通记录数据")
        
        eval1 = Evaluation(
            probation_id=1,
            evaluation_type="MENTOR",
            stage="入职适应期",
            evaluator_id="M001",
            evaluator_name="张导师",
            score=85.0,
            comments="适应能力强，学习态度积极",
            strengths="学习能力强，沟通顺畅",
            improvements="代码规范需要加强",
            evaluation_date=today - timedelta(days=40),
            is_submitted=True
        )
        eval2 = Evaluation(
            probation_id=1,
            evaluation_type="MENTOR",
            stage="技能学习期",
            evaluator_id="M001",
            evaluator_name="张导师",
            score=78.0,
            comments="能够完成任务，但质量有待提升",
            strengths="技术掌握快，能独立解决问题",
            improvements="代码质量需要提升，单元测试覆盖率不够",
            evaluation_date=today - timedelta(days=10),
            is_submitted=True
        )
        eval3 = Evaluation(
            probation_id=1,
            evaluation_type="SELF",
            stage="技能学习期",
            evaluator_id="E001",
            evaluator_name="新员工A",
            score=82.0,
            comments="自评：基本达到预期目标",
            strengths="学习能力强，团队协作好",
            improvements="技术深度不够，需要多实践",
            evaluation_date=today - timedelta(days=11),
            is_submitted=True
        )
        db.add_all([eval1, eval2, eval3])
        db.commit()
        print("已创建评价数据")
        
        material1 = ProbationMaterial(
            probation_id=1,
            material_type="工作总结",
            material_name="试用期月度工作总结.docx",
            file_path="/files/E001/monthly_report.docx",
            submitter_id="E001",
            submitter_name="新员工A",
            submit_date=today - timedelta(days=30),
            is_approved=True
        )
        material2 = ProbationMaterial(
            probation_id=1,
            material_type="转正申请",
            material_name="转正申请表.pdf",
            file_path="/files/E001/confirmation_form.pdf",
            submitter_id="E001",
            submitter_name="新员工A",
            submit_date=today - timedelta(days=5),
            is_approved=False
        )
        db.add_all([material1, material2])
        db.commit()
        print("已创建转正材料数据")
        
        print("演示数据初始化完成！")
        print("\n=== 演示账号信息 ===")
        print("员工E001：新员工A - 技术部 - 剩余30天到期")
        print("员工E002：新员工B - 产品部 - 剩余10天到期（即将到期）")
        print("员工E003：新员工C - 技术部 - 剩余60天到期（未绑定导师）")
        print("导师M001：张导师 - 技术部")
        print("导师M002：李导师 - 产品部")
        
    except Exception as e:
        db.rollback()
        print(f"初始化数据失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_demo_data()
