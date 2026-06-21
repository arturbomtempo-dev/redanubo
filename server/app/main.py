import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.db.registry
from app.api.routes.auth_routes import router as auth_router
from app.api.routes.axis_routes import router as axis_router
from app.api.routes.competency_routes import router as competency_router
from app.api.routes.config_routes import router as config_router
from app.api.routes.correction_routes import router as correction_router
from app.api.routes.essay_routes import router as essay_router
from app.api.routes.health_routes import router as health_router
from app.api.routes.model_pricing_routes import router as model_pricing_router
from app.api.routes.prompt_routes import router as prompt_router
from app.api.routes.teacher_routes import router as teacher_router
from app.api.routes.testimonial_routes import router as testimonial_router
from app.api.routes.theme_routes import router as theme_router
from app.api.routes.transcription_routes import router as transcription_router
from app.api.routes.user_routes import router as user_router
from app.core.config import settings
from app.handlers.error_handlers import register_exception_handlers
from app.worker import main as run_worker

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    worker_thread = threading.Thread(
        target=run_worker, daemon=True, name='correction-worker'
    )
    worker_thread.start()
    logger.info('Correction worker started in background thread.')
    yield


app = FastAPI(
    title='RedaNubo API',
    description='API for RedaNubo community platform',
    version='1.0.0',
    lifespan=lifespan,
    redirect_slashes=False,
)

allowed_origins = [
    origin.strip()
    for origin in settings.cors_allowed_origins.split(',')
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

register_exception_handlers(app)
app.include_router(health_router)
app.include_router(user_router)
app.include_router(axis_router)
app.include_router(theme_router)
app.include_router(essay_router)
app.include_router(correction_router)
app.include_router(competency_router)
app.include_router(transcription_router)
app.include_router(prompt_router)
app.include_router(config_router)
app.include_router(teacher_router)
app.include_router(auth_router)
app.include_router(testimonial_router)
app.include_router(model_pricing_router)


@app.get('/', tags=['root'])
def root():
    """Root endpoint - API status check"""
    return {
        'message': 'RedaNubo API is running',
        'version': '1.0.0',
        'status': 'operational',
    }
