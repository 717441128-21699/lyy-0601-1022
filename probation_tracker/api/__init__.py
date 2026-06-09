from fastapi import APIRouter

from .probation import router as probation_router
from .mentor import router as mentor_router
from .stage_goals import router as stage_goals_router
from .communication import router as communication_router
from .evaluation import router as evaluation_router
from .materials import router as materials_router
from .results import router as results_router
from .todo import router as todo_router
from .summary import router as summary_router

api_router = APIRouter()

api_router.include_router(probation_router)
api_router.include_router(mentor_router)
api_router.include_router(stage_goals_router)
api_router.include_router(communication_router)
api_router.include_router(evaluation_router)
api_router.include_router(materials_router)
api_router.include_router(results_router)
api_router.include_router(todo_router)
api_router.include_router(summary_router)

__all__ = ["api_router"]
