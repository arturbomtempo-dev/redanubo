from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter(tags=['Health'])


@router.get('/health', include_in_schema=False)
def health_check() -> JSONResponse:
    return JSONResponse(content={'status': 'ok'})
