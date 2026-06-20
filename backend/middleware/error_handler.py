"""
全局异常处理和中间件

提供以下功能：
1. 全局异常捕获和统一错误响应
2. 请求日志记录
3. 接口超时处理
4. 请求限流
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import SQLAlchemyError
from pydantic import ValidationError
import time
import logging
import traceback
from typing import Callable
import asyncio
from concurrent.futures import TimeoutError

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AppException(Exception):
    """应用自定义异常"""
    def __init__(self, code: int, message: str, details: dict = None):
        self.code = code
        self.message = message
        self.details = details or {}


class TimeoutException(Exception):
    """超时异常"""
    def __init__(self, message: str = "请求超时"):
        self.message = message


class RateLimitException(Exception):
    """限流异常"""
    def __init__(self, message: str = "请求过于频繁，请稍后再试"):
        self.message = message


class ContentFilterException(Exception):
    """内容过滤异常"""
    def __init__(self, message: str = "内容不符合规范"):
        self.message = message


async def app_exception_handler(request: Request, exc: AppException):
    """自定义异常处理"""
    logger.error(f"AppException: {exc.message}", extra={"details": exc.details})
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "code": exc.code,
            "msg": exc.message,
            "data": exc.details
        }
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """HTTP异常处理"""
    logger.error(f"HTTPException: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.status_code,
            "msg": str(exc.detail),
            "data": None
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """请求验证异常处理"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"]
        })
    
    logger.warning(f"Validation error: {errors}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "code": 422,
            "msg": "请求参数验证失败",
            "data": {"errors": errors}
        }
    )


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """数据库异常处理"""
    logger.error(f"Database error: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "msg": "数据库操作失败，请稍后重试",
            "data": None
        }
    )


async def generic_exception_handler(request: Request, exc: Exception):
    """通用异常处理"""
    logger.error(f"Unhandled exception: {str(exc)}\n{traceback.format_exc()}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "msg": "服务器内部错误，请稍后重试",
            "data": None
        }
    )


async def timeout_exception_handler(request: Request, exc: TimeoutException):
    """超时异常处理"""
    logger.warning(f"Request timeout: {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_504_GATEWAY_TIMEOUT,
        content={
            "code": 504,
            "msg": exc.message,
            "data": None
        }
    )


async def rate_limit_exception_handler(request: Request, exc: RateLimitException):
    """限流异常处理"""
    logger.warning(f"Rate limit exceeded: {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "code": 429,
            "msg": exc.message,
            "data": None
        }
    )


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件"""
    
    async def dispatch(self, request: Request, call_next: Callable):
        # 记录请求开始时间
        start_time = time.time()
        
        # 记录请求信息
        logger.info(f"Request started: {request.method} {request.url.path}")
        
        try:
            response = await call_next(request)
            
            # 计算请求耗时
            process_time = time.time() - start_time
            
            # 添加响应头
            response.headers["X-Process-Time"] = f"{process_time:.3f}s"
            
            # 记录请求完成
            logger.info(
                f"Request completed: {request.method} {request.url.path} "
                f"- Status: {response.status_code} - Time: {process_time:.3f}s"
            )
            
            return response
            
        except Exception as exc:
            process_time = time.time() - start_time
            logger.error(
                f"Request failed: {request.method} {request.url.path} "
                f"- Time: {process_time:.3f}s - Error: {str(exc)}"
            )
            raise


class TimeoutMiddleware(BaseHTTPMiddleware):
    """超时控制中间件"""
    
    def __init__(self, app, timeout: float = 30.0):
        super().__init__(app)
        self.timeout = timeout
    
    async def dispatch(self, request: Request, call_next: Callable):
        try:
            return await asyncio.wait_for(
                call_next(request),
                timeout=self.timeout
            )
        except asyncio.TimeoutError:
            raise TimeoutException(f"请求处理超时（{self.timeout}秒）")


class RateLimitMiddleware(BaseHTTPMiddleware):
    """简单限流中间件"""
    
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.request_counts = {}  # 实际应用中应使用Redis
    
    async def dispatch(self, request: Request, call_next: Callable):
        # 获取客户端IP
        client_ip = request.client.host if request.client else "unknown"
        current_minute = int(time.time() / 60)
        
        # 构建限流键
        key = f"{client_ip}:{current_minute}"
        
        # 检查请求计数
        if key in self.request_counts:
            if self.request_counts[key] >= self.requests_per_minute:
                raise RateLimitException()
            self.request_counts[key] += 1
        else:
            # 清理旧数据
            self.request_counts = {
                k: v for k, v in self.request_counts.items()
                if int(k.split(":")[1]) >= current_minute - 1
            }
            self.request_counts[key] = 1
        
        return await call_next(request)


class CORSSecurityMiddleware(BaseHTTPMiddleware):
    """CORS安全中间件"""
    
    async def dispatch(self, request: Request, call_next: Callable):
        response = await call_next(request)
        
        # 添加安全头
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        return response


def register_exception_handlers(app):
    """注册所有异常处理器"""
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
    app.add_exception_handler(TimeoutException, timeout_exception_handler)
    app.add_exception_handler(RateLimitException, rate_limit_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)


def register_middlewares(app):
    """注册所有中间件"""
    app.add_middleware(RequestLoggingMiddleware)
    # app.add_middleware(TimeoutMiddleware, timeout=30.0)
    # app.add_middleware(RateLimitMiddleware, requests_per_minute=60)
    app.add_middleware(CORSSecurityMiddleware)
