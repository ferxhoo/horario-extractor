from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
import phonenumbers


class EstudianteCreate(BaseModel):
    tipo_documento: str = Field(..., max_length=50, description="Tipo de documento")
    identificacion: str = Field(..., max_length=50, description="Número de identificación")
    nombres: str = Field(..., max_length=100, description="Nombres del estudiante")
    primer_apellido: str = Field(..., max_length=50, description="Primer apellido")
    segundo_apellido: Optional[str] = Field(None, max_length=50, description="Segundo apellido")
    correo_institucional: Optional[EmailStr] = Field(None, description="Correo institucional")
    telefono: Optional[str] = Field(None, max_length=20, description="Número de teléfono")
    url_foto: Optional[str] = Field(None, max_length=255, description="URL de la foto")
    
    @validator('identificacion')
    def validar_identificacion(cls, v):
        if not v.strip():
            raise ValueError('La identificación no puede estar vacía')
        return v.strip()
    
    @validator('nombres', 'primer_apellido')
    def validar_texto_requerido(cls, v):
        if not v.strip():
            raise ValueError('Este campo no puede estar vacío')
        return v.strip()
    
    @validator('telefono')
    def validar_telefono(cls, v):
        if v and v.strip():
            try:
                # Intentar parsear el teléfono con código de país Colombia por defecto
                parsed = phonenumbers.parse(v, "CO")
                if not phonenumbers.is_valid_number(parsed):
                    raise ValueError('Número de teléfono inválido')
            except phonenumbers.NumberParseException:
                raise ValueError('Formato de teléfono inválido')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "tipo_documento": "CC",
                "identificacion": "123456789",
                "nombres": "JUAN FERNANDO",
                "primer_apellido": "FLOREZ",
                "segundo_apellido": "SILGADO",
                "correo_institucional": "juan.florez@universidad.edu.co",
                "telefono": "+573001234567"
            }
        }


class PersonaResponse(BaseModel):
    id_persona: int
    tipo_documento: str
    identificacion: str
    nombres: str
    primer_apellido: str
    segundo_apellido: Optional[str]
    correo_institucional: Optional[str]
    telefono: Optional[str]
    url_foto: Optional[str]
    activo: bool
    fecha_registro: datetime
    
    class Config:
        from_attributes = True


class EstudianteResponse(BaseModel):
    id_estudiante: int
    id_persona: int
    activo: bool
    fecha_registro: datetime
    persona: PersonaResponse
    
    class Config:
        from_attributes = True