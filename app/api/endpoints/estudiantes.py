from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database.connection import get_db
from app.schema.estudiante import EstudianteCreate, EstudianteResponse
from app.services.estudiante_service import EstudianteService

router = APIRouter(prefix="/estudiantes", tags=["Estudiantes"])


@router.post(
    "",
    response_model=EstudianteResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un nuevo estudiante"
)
async def crear_estudiante(
    estudiante_data: EstudianteCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Crea un nuevo estudiante con su información personal.
    
    - **tipo_documento**: Tipo de documento (CC, TI, CE, etc.)
    - **identificacion**: Número de identificación único
    - **nombres**: Nombres del estudiante
    - **primer_apellido**: Primer apellido
    - **segundo_apellido**: Segundo apellido (opcional)
    - **correo_institucional**: Correo institucional (opcional)
    - **telefono**: Número de teléfono (opcional)
    """
    service = EstudianteService(db)
    
    try:
        estudiante = await service.crear_estudiante(estudiante_data)
        return estudiante
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/{identificacion}",
    response_model=EstudianteResponse,
    summary="Obtener estudiante por identificación"
)
async def obtener_estudiante(
    identificacion: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Obtiene la información de un estudiante por su número de identificación.
    """
    service = EstudianteService(db)
    estudiante = await service.obtener_estudiante_por_identificacion(identificacion)
    
    if not estudiante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe un estudiante con identificación {identificacion}"
        )
    
    return estudiante


@router.get(
    "",
    response_model=List[EstudianteResponse],
    summary="Listar todos los estudiantes"
)
async def listar_estudiantes(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Lista todos los estudiantes registrados con paginación.
    """
    service = EstudianteService(db)
    estudiantes = await service.listar_estudiantes(skip=skip, limit=limit)
    return estudiantes