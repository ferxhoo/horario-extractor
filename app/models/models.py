from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Time, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from app.database.connection import Base


class Persona(Base):
    __tablename__ = "personas"

    id_persona = Column(Integer, primary_key=True, index=True)
    tipo_documento = Column(String(50), nullable=False)
    identificacion = Column(String(50), nullable=False, unique=True, index=True)
    nombres = Column(String(100), nullable=False)
    primer_apellido = Column(String(50), nullable=False)
    segundo_apellido = Column(String(50), nullable=True)
    correo_institucional = Column(String(100), nullable=True, index=True)
    telefono = Column(String(20), nullable=True)
    url_foto = Column(String(255), nullable=True)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc), 
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)

    # Relaciones
    estudiante = relationship("Estudiante", back_populates="persona", uselist=False)
    docente = relationship("Docente", back_populates="persona", uselist=False)


class Estudiante(Base):
    __tablename__ = "estudiantes"

    id_estudiante = Column(Integer, primary_key=True, index=True)
    id_persona = Column(Integer, ForeignKey("personas.id_persona"), nullable=False, index=True)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)

    # Relaciones
    persona = relationship("Persona", back_populates="estudiante")
    horarios_semestrales = relationship("HorarioSemestral", back_populates="estudiante")


class Docente(Base):
    __tablename__ = "docentes"

    id_docente = Column(Integer, primary_key=True, index=True)
    id_persona = Column(Integer, ForeignKey("personas.id_persona"), nullable=False, index=True)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)

    # Relaciones
    persona = relationship("Persona", back_populates="docente")
    detalles_horario = relationship("DetalleHorario", back_populates="docente")
    materias = relationship("DocenteMateria", back_populates="docente")


class Facultad(Base):
    __tablename__ = "facultades"
    
    id_facultad = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)
    
    # Relaciones
    programas = relationship("Programa", back_populates="facultad")


class Programa(Base):
    __tablename__ = "programas"
    
    id_programa = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    id_facultad = Column(Integer, ForeignKey("facultades.id_facultad"), nullable=False)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)
    
    # Relaciones
    facultad = relationship("Facultad", back_populates="programas")
    materias = relationship("Materia", back_populates="programa")


class Materia(Base):
    __tablename__ = "materias"
    
    id_materia = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(20), nullable=False, index=True)
    nombre = Column(String(100), nullable=False)
    grupo = Column(String(10), nullable=True)
    id_programa = Column(Integer, ForeignKey("programas.id_programa"), nullable=False, index=True)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)
    
    # Constraint: código + grupo deben ser únicos
    __table_args__ = (
        UniqueConstraint('codigo', 'grupo', name='uq_materia_codigo_grupo'),
    )
    
    # Relaciones
    programa = relationship("Programa", back_populates="materias")
    detalles_horario = relationship("DetalleHorario", back_populates="materia")
    docentes = relationship("DocenteMateria", back_populates="materia")


class RecursoFisico(Base):
    __tablename__ = "recursos_fisicos"
    
    id_recurso_fisico = Column(Integer, primary_key=True, index=True)
    nomenclatura = Column(String(50), nullable=True, unique=True, index=True)
    bloque = Column(String(50), nullable=True)
    localizacion = Column(String(100), nullable=True)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)
    
    # Relaciones
    detalles_horario = relationship("DetalleHorario", back_populates="recurso_fisico")


class PeriodoAcademico(Base):
    __tablename__ = "periodos_academicos"
    
    id_periodo = Column(Integer, primary_key=True, index=True)
    anio = Column(Integer, nullable=False)
    periodo = Column(Integer, nullable=False)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)
    
    # Constraint: año + periodo deben ser únicos
    __table_args__ = (
        UniqueConstraint('anio', 'periodo', name='uq_periodo_anio_periodo'),
    )
    
    # Relaciones
    horarios_semestrales = relationship("HorarioSemestral", back_populates="periodo_academico")


class HorarioSemestral(Base):
    __tablename__ = "horarios_semestrales"
    
    id_horario_semestral = Column(Integer, primary_key=True, index=True)
    semestre = Column(Integer, nullable=False)
    id_periodo = Column(Integer, ForeignKey("periodos_academicos.id_periodo"), nullable=False, index=True)
    id_estudiante = Column(Integer, ForeignKey("estudiantes.id_estudiante"), nullable=False, index=True)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)
    
    # Constraint: un estudiante solo puede tener un horario por periodo
    __table_args__ = (
        UniqueConstraint('id_estudiante', 'id_periodo', name='uq_horario_estudiante_periodo'),
    )
    
    # Relaciones
    periodo_academico = relationship("PeriodoAcademico", back_populates="horarios_semestrales")
    estudiante = relationship("Estudiante", back_populates="horarios_semestrales")
    detalles_horario = relationship("DetalleHorario", back_populates="horario_semestral")


class DetalleHorario(Base):
    __tablename__ = "detalles_horario"
    
    id_detalle_horario = Column(Integer, primary_key=True, index=True)
    dia = Column(String(20), nullable=False)
    hora_inicio = Column(Time, nullable=False)
    hora_fin = Column(Time, nullable=False)
    id_materia = Column(Integer, ForeignKey("materias.id_materia"), nullable=False, index=True)
    id_docente = Column(Integer, ForeignKey("docentes.id_docente"), nullable=True, index=True)
    id_recurso_fisico = Column(Integer, ForeignKey("recursos_fisicos.id_recurso_fisico"), nullable=True)
    id_horario_semestral = Column(Integer, ForeignKey("horarios_semestrales.id_horario_semestral"), nullable=False)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)
    
    # Relaciones
    materia = relationship("Materia", back_populates="detalles_horario")
    docente = relationship("Docente", back_populates="detalles_horario")
    recurso_fisico = relationship("RecursoFisico", back_populates="detalles_horario")
    horario_semestral = relationship("HorarioSemestral", back_populates="detalles_horario")


class DocenteMateria(Base):
    __tablename__ = "docentes_materias"
    
    id_docente = Column(Integer, ForeignKey("docentes.id_docente"), primary_key=True)
    id_materia = Column(Integer, ForeignKey("materias.id_materia"), primary_key=True)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    fecha_ultima_actualizacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    activo = Column(Boolean, default=True)
    
    # Relaciones
    docente = relationship("Docente", back_populates="materias")
    materia = relationship("Materia", back_populates="docentes")