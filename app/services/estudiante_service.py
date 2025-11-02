from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional, List

from app.models.models import Persona, Estudiante
from app.schema.estudiante import EstudianteCreate, EstudianteResponse


class EstudianteService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def crear_estudiante(self, estudiante_data: EstudianteCreate) -> EstudianteResponse:
        """Crea un nuevo estudiante con su información personal"""
        
        # Verificar si ya existe una persona con esa identificación
        stmt = select(Persona).where(Persona.identificacion == estudiante_data.identificacion)
        result = await self.db.execute(stmt)
        persona_existente = result.scalar_one_or_none()
        
        if persona_existente:
            # Verificar si ya es estudiante
            stmt_estudiante = select(Estudiante).where(
                Estudiante.id_persona == persona_existente.id_persona
            )
            result_estudiante = await self.db.execute(stmt_estudiante)
            estudiante_existente = result_estudiante.scalar_one_or_none()
            
            if estudiante_existente:
                raise ValueError(
                    f"Ya existe un estudiante con identificación {estudiante_data.identificacion}"
                )
            
            # Crear solo el registro de estudiante
            nuevo_estudiante = Estudiante(
                id_persona=persona_existente.id_persona
            )
            self.db.add(nuevo_estudiante)
        else:
            # Crear persona y estudiante
            nueva_persona = Persona(
                tipo_documento=estudiante_data.tipo_documento,
                identificacion=estudiante_data.identificacion,
                nombres=estudiante_data.nombres,
                primer_apellido=estudiante_data.primer_apellido,
                segundo_apellido=estudiante_data.segundo_apellido,
                correo_institucional=estudiante_data.correo_institucional,
                telefono=estudiante_data.telefono,
                url_foto=estudiante_data.url_foto
            )
            self.db.add(nueva_persona)
            await self.db.flush()  # Para obtener el id_persona
            
            nuevo_estudiante = Estudiante(
                id_persona=nueva_persona.id_persona
            )
            self.db.add(nuevo_estudiante)
        
        await self.db.commit()
        await self.db.refresh(nuevo_estudiante)
        
        # Cargar la relación con persona
        stmt = select(Estudiante).options(
            selectinload(Estudiante.persona)
        ).where(Estudiante.id_estudiante == nuevo_estudiante.id_estudiante)
        result = await self.db.execute(stmt)
        estudiante_completo = result.scalar_one()
        
        return estudiante_completo
    
    async def obtener_estudiante_por_identificacion(
        self, 
        identificacion: str
    ) -> Optional[EstudianteResponse]:
        """Obtiene un estudiante por su número de identificación"""
        
        stmt = select(Estudiante).join(
            Persona
        ).options(
            selectinload(Estudiante.persona)
        ).where(
            Persona.identificacion == identificacion,
            Estudiante.activo == True
        )
        
        result = await self.db.execute(stmt)
        estudiante = result.scalar_one_or_none()
        
        return estudiante
    
    async def obtener_estudiante_por_id(
        self, 
        id_estudiante: int
    ) -> Optional[Estudiante]:
        """Obtiene un estudiante por su ID"""
        
        stmt = select(Estudiante).options(
            selectinload(Estudiante.persona)
        ).where(
            Estudiante.id_estudiante == id_estudiante,
            Estudiante.activo == True
        )
        
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def listar_estudiantes(
        self, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[EstudianteResponse]:
        """Lista todos los estudiantes activos con paginación"""
        
        stmt = select(Estudiante).options(
            selectinload(Estudiante.persona)
        ).where(
            Estudiante.activo == True
        ).offset(skip).limit(limit)
        
        result = await self.db.execute(stmt)
        return result.scalars().all()