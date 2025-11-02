# API de Gestión de Horarios Estudiantiles 📚

API REST desarrollada con FastAPI para la gestión automatizada de horarios académicos estudiantiles. Permite cargar reportes PDF de horarios y procesarlos automáticamente para llenar la base de datos.

## 🚀 Características

- **Gestión de Estudiantes**: CRUD completo de estudiantes
- **Carga de PDFs**: Upload de reportes de horario simulando almacenamiento en S3
- **Procesamiento Automático**: Extracción y parseo automático de información de PDFs
- **Base de Datos Asíncrona**: SQLite con SQLAlchemy asíncrono
- **Validación Robusta**: Validación de datos con Pydantic
- **Dockerizado**: Configuración completa con Docker y Docker Compose

## 📋 Requisitos Previos

- Docker y Docker Compose
- Python 3.12.10 (si ejecutas sin Docker)

## 🛠️ Instalación y Configuración

### 1. Clonar el repositorio

```bash
git clone <tu-repositorio>
cd horario-extractor
```

### 2. Configurar variables de entorno

Copia el archivo de ejemplo y ajusta según necesites:

```bash
cp .env.example .env
```

### 3. Ejecutar con Docker

```bash
# Construir y levantar el contenedor
docker-compose up --build

# En modo detached
docker-compose up -d
```

La API estará disponible en: `http://localhost:8000`

### 4. Ejecutar sin Docker (Desarrollo)

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r docker/requirements/dev.txt

# Ejecutar la aplicación
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 📚 Documentación de la API

Una vez que la aplicación esté ejecutándose, puedes acceder a:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 Endpoints Principales

### Estudiantes

#### Crear Estudiante
```http
POST /api/v1/estudiantes
Content-Type: application/json

{
  "tipo_documento": "CC",
  "identificacion": "123456789",
  "nombres": "JUAN FERNANDO",
  "primer_apellido": "FLOREZ",
  "segundo_apellido": "SILGADO",
  "correo_institucional": "juan.florez@universidad.edu.co",
  "telefono": "+573001234567"
}
```

#### Obtener Estudiante
```http
GET /api/v1/estudiantes/{identificacion}
```

#### Listar Estudiantes
```http
GET /api/v1/estudiantes?skip=0&limit=10
```

### Horarios

#### Subir PDF de Horario
```http
POST /api/v1/horarios/upload/{identificacion}
Content-Type: multipart/form-data

file: reporteHorario.pdf
```

**Nota**: El estudiante debe estar registrado previamente. El PDF se guarda en `uploads/{identificacion}/`.

#### Procesar PDF y Llenar Base de Datos
```http
POST /api/v1/horarios/procesar/{identificacion}
Content-Type: application/json

{
  "nombre_archivo": "reporteHorario.pdf"
}
```

Este endpoint:
1. Extrae el texto del PDF
2. Parsea la información (materias, horarios, docentes, recursos)
3. Crea/actualiza registros en la base de datos
4. Retorna un resumen del procesamiento

## 📁 Estructura del Proyecto

```
horario-extractor/
├── app/
│   ├── api/
│   │   └── routers/
│   │       ├── estudiantes.py      # Endpoints de estudiantes
│   │       └── horarios.py         # Endpoints de horarios
│   ├── core/
│   │   └── config.py               # Configuración de la app
│   ├── database/
│   │   └── connection.py           # Conexión a BD
│   ├── models/
│   │   └── models.py               # Modelos SQLAlchemy
│   ├── schemas/
│   │   ├── estudiante.py           # Schemas de estudiantes
│   │   └── horario.py              # Schemas de horarios
│   └── services/
│       ├── estudiante_service.py   # Lógica de negocio estudiantes
│       └── horario_service.py      # Lógica de procesamiento PDF
├── docker/
│   ├── requirements/
│   │   ├── base.txt
│   │   ├── dev.txt
│   │   └── prod.txt
│   └── Dockerfile
├── uploads/                        # PDFs de estudiantes
├── .env.example
├── docker-compose.yml
├── main.py
└── README.md
```

## 🗄️ Modelo de Base de Datos

La base de datos incluye las siguientes tablas principales:

- **personas**: Información personal
- **estudiantes**: Registro de estudiantes
- **docentes**: Registro de docentes
- **materias**: Materias académicas
- **recursos_fisicos**: Salones y espacios
- **periodos_academicos**: Periodos académicos
- **horarios_semestrales**: Horarios por semestre
- **detalles_horario**: Detalles de cada clase

## 🔍 Ejemplo de Flujo Completo

```bash
# 1. Crear un estudiante
curl -X POST "http://localhost:8000/api/v1/estudiantes" \
  -H "Content-Type: application/json" \
  -d '{
    "tipo_documento": "CC",
    "identificacion": "123456789",
    "nombres": "JUAN FERNANDO",
    "primer_apellido": "FLOREZ",
    "segundo_apellido": "SILGADO"
  }'

# 2. Subir el PDF del horario
curl -X POST "http://localhost:8000/api/v1/horarios/upload/123456789" \
  -F "file=@reporteHorario.pdf"

# 3. Procesar el PDF
curl -X POST "http://localhost:8000/api/v1/horarios/procesar/123456789" \
  -H "Content-Type: application/json" \
  -d '{"nombre_archivo": "reporteHorario.pdf"}'

# 4. Verificar el estudiante
curl "http://localhost:8000/api/v1/estudiantes/1067596337"
```

## 🧪 Testing

```bash
# Ejecutar tests
pytest

# Con cobertura
pytest --cov=app tests/
```

## 🐛 Troubleshooting

### El PDF no se procesa correctamente

- Verifica que el formato del PDF coincida con el esperado
- Revisa los logs para ver errores específicos de parseo
- Asegúrate de que el PDF contenga texto extraíble (no sea una imagen)

### Error "Estudiante no existe"

- Primero debes crear el estudiante usando el endpoint POST /estudiantes
- Verifica que la identificación sea correcta

### Problemas con la base de datos

```bash
# Eliminar la base de datos y empezar de cero
rm inclusion.db
docker-compose restart
```

## 📝 Notas Importantes

1. **Simulación de S3**: Los archivos se guardan localmente en `uploads/`. En producción, deberías integrar con un servicio real como AWS S3.

2. **Parseo de PDF**: El parseo está optimizado para el formato específico del PDF de ejemplo. Si el formato cambia, necesitarás ajustar las expresiones regulares en `horario_service.py`.

3. **Base de Datos**: En desarrollo usa SQLite. Para producción, cambia a PostgreSQL modificando `DATABASE_URL` en `.env`.

4. **Validación**: Los teléfonos se validan con código de país Colombia (+57) por defecto.

## 🔐 Seguridad

- Cambia `SECRET_KEY` en producción
- Configura CORS apropiadamente
- Implementa autenticación JWT para endpoints sensibles
- Valida y sanitiza todos los inputs

## 🚀 Despliegue en Producción

1. Actualiza `docker/requirements/prod.txt` con dependencias de producción
2. Configura PostgreSQL en lugar de SQLite
3. Usa variables de entorno seguras
4. Configura un servidor HTTPS
5. Implementa monitoreo y logging

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.

## 👥 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📧 Contacto

Para preguntas o soporte, contacta al equipo de desarrollo.