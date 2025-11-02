from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
import os

from app.database.connection import get_db
from app.schema.horario import HorarioUploadResponse, HorarioProcesamientoResponse
from app.services.horario_service import HorarioService
from app.services.estudiante_service import EstudianteService

router = APIRouter(prefix="/horarios", tags=["Horarios"])

UPLOAD_DIR = "uploads"


@router.post(
    "/upload/{identificacion}",
    response_model=HorarioUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Subir PDF de horario del estudiante"
)
async def subir_horario_pdf(
    identificacion: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Sube el PDF del reporte de horario de un estudiante.
    Simula almacenamiento en S3 guardando en carpeta local.
    
    - **identificacion**: Número de identificación del estudiante
    - **file**: Archivo PDF del reporte de horario
    """
    # Validar tipo de archivo
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se permiten archivos PDF"
        )
    
    # Verificar que el estudiante existe
    estudiante_service = EstudianteService(db)
    estudiante = await estudiante_service.obtener_estudiante_por_identificacion(identificacion)
    
    if not estudiante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe un estudiante con identificación {identificacion}"
        )
    
    # Crear directorio para el estudiante
    student_dir = os.path.join(UPLOAD_DIR, identificacion)
    os.makedirs(student_dir, exist_ok=True)
    
    # Guardar el archivo
    file_path = os.path.join(student_dir, file.filename)
    
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        return HorarioUploadResponse(
            mensaje="Archivo PDF subido exitosamente",
            identificacion=identificacion,
            nombre_archivo=file.filename,
            ruta_archivo=file_path,
            tamaño_bytes=len(content)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al guardar el archivo: {str(e)}"
        )


@router.post(
    "/procesar/{identificacion}",
    response_model=HorarioProcesamientoResponse,
    summary="Procesar PDF y llenar base de datos"
)
async def procesar_horario_pdf(
    identificacion: str,
    nombre_archivo: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Procesa el PDF del horario del estudiante y llena automáticamente
    la base de datos con la información extraída.
    
    - **identificacion**: Número de identificación del estudiante
    - **nombre_archivo**: Nombre del archivo PDF a procesar
    """
    # Verificar que el estudiante existe
    estudiante_service = EstudianteService(db)
    estudiante = await estudiante_service.obtener_estudiante_por_identificacion(identificacion)
    
    if not estudiante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe un estudiante con identificación {identificacion}"
        )
    
    # Verificar que el archivo existe
    file_path = os.path.join(UPLOAD_DIR, identificacion, nombre_archivo)
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró el archivo {nombre_archivo} para el estudiante {identificacion}"
        )
    
    # Procesar el PDF
    horario_service = HorarioService(db)
    
    try:
        resultado = await horario_service.procesar_pdf_horario(
            file_path=file_path,
            identificacion=identificacion
        )
        return resultado
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al procesar el PDF: {str(e)}"
        )