from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from probation_tracker.config import settings
from probation_tracker.database import engine, Base
from probation_tracker.api import api_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="人力资源试用期跟进后端服务，提供员工试用档案管理、导师绑定、阶段目标维护、沟通记录、评价提交、结果流转等功能",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["根路径"])
def root():
    return {
        "message": "人力资源试用期跟进服务",
        "version": "1.0.0",
        "docs": "/docs",
        "api_prefix": settings.API_V1_STR
    }


@app.get("/health", tags=["健康检查"])
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
