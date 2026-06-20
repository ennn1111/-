from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from database import engine, Base
from routers import student, profile, resource, record, knowledge, agent, path, evaluation, qa
from middleware import register_exception_handlers, register_middlewares

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="个性化学习多智能体系统",
    description="基于FastAPI的个性化学习多智能体后端服务",
    version="1.0.0",
    lifespan=lifespan
)

# 注册异常处理器
register_exception_handlers(app)

# 注册中间件
register_middlewares(app)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(student.router, prefix="/api/student", tags=["学生管理"])
app.include_router(profile.router, prefix="/api/profile", tags=["学习画像"])
app.include_router(resource.router, prefix="/api/resource", tags=["学习资源"])
app.include_router(record.router, prefix="/api/record", tags=["学习记录"])
app.include_router(knowledge.router, prefix="/api/knowledge", tags=["知识库"])
app.include_router(agent.router, prefix="/api/agent", tags=["智能体服务"])
app.include_router(path.router, prefix="/api/path", tags=["学习路径"])
app.include_router(evaluation.router, prefix="/api/evaluation", tags=["学习效果评估"])
app.include_router(qa.router, prefix="/api/qa", tags=["智能答疑"])

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return {"message": "个性化学习多智能体系统后端服务"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}