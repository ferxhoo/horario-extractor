from pydantic import BaseModel, Field
from typing import List, Optional


class HorarioUploadResponse(BaseModel):
    mensaje: str
    identificacion: str
    nombre_archivo: str
    ruta_archivo: str
    tamaño_bytes: int


class MateriaProcesamientoInfo(BaseModel):
    codigo: str
    nombre: str
    grupo: str
    clases_registradas: int


class DocenteProcesamientoInfo(BaseModel):
    identificacion: str
    nombre: str


class RecursoFisicoProcesamientoInfo(BaseModel):
    nomenclatura: str
    bloque: str
    localizacion: str


class HorarioProcesamientoResponse(BaseModel):
    mensaje: str
    identificacion_estudiante: str
    periodo_academico: str
    semestre: int
    total_horas: int
    materias_procesadas: List[MateriaProcesamientoInfo]
    docentes_procesados: List[DocenteProcesamientoInfo]
    recursos_fisicos_procesados: List[RecursoFisicoProcesamientoInfo]
    clases_registradas: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "mensaje": "Horario procesado exitosamente",
                "identificacion_estudiante": "123456789",
                "periodo_academico": "2025-2",
                "semestre": 6,
                "total_horas": 19,
                "materias_procesadas": [
                    {
                        "codigo": "AE014",
                        "nombre": "FUNDAMENTOS DE ADMINISTRACION",
                        "grupo": "01-CAMPUS",
                        "clases_registradas": 1
                    }
                ],
                "docentes_procesados": [
                    {
                        "identificacion": "1065631077",
                        "nombre": "ADOLFO DUARTE RUEDA"
                    }
                ],
                "recursos_fisicos_procesados": [
                    {
                        "nomenclatura": "301-INFORMATICA",
                        "bloque": "BLOQUE I",
                        "localizacion": "Campus Universitario"
                    }
                ],
                "clases_registradas": 12
            }
        }