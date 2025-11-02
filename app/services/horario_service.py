from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, time
from typing import List, Dict, Optional, Tuple
import re
import PyPDF2

from app.models.models import (
    Estudiante, Persona, Docente, Materia, RecursoFisico,
    PeriodoAcademico, HorarioSemestral, DetalleHorario,
    DocenteMateria, Programa, Facultad
)
from app.schema.horario import (
    HorarioProcesamientoResponse, MateriaProcesamientoInfo,
    DocenteProcesamientoInfo, RecursoFisicoProcesamientoInfo
)


class HorarioService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.dias_semana = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
    
    def extraer_texto_pdf(self, file_path: str) -> str:
        """Extrae el texto de un archivo PDF"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                texto = ""
                for page in pdf_reader.pages:
                    texto += page.extract_text()
                return texto
        except Exception as e:
            raise ValueError(f"Error al leer el PDF: {str(e)}")
    
    def parsear_horario(self, texto: str) -> Dict:
        """Parsea el texto del PDF y extrae la información del horario"""
        
        # Extraer información básica del estudiante
        info_basica = self._extraer_info_basica(texto)
        
        # Extraer docentes
        docentes = self._extraer_docentes(texto)
        
        # Extraer recursos físicos
        recursos = self._extraer_recursos_fisicos(texto)
        
        # Extraer materias con horarios
        materias = self._extraer_materias_con_horarios(texto, docentes, recursos)
        
        return {
            **info_basica,
            'docentes': docentes,
            'recursos': recursos,
            'materias': materias
        }
    
    def _extraer_info_basica(self, texto: str) -> Dict:
        """Extrae información básica del estudiante"""
        
        try:
            # Buscar la línea que contiene Programa, Nombre y Documento
            # Ejemplo: INGENIERIA DE SISTEMAS JUAN FERNANDO FLOREZ SILGADO 1067596337
            
            # Primero encontrar el encabezado
            if 'Programa' not in texto or 'Nombre del Estudiante' not in texto:
                raise ValueError("No se encontró el encabezado del documento")
            
            # Buscar la sección entre el encabezado y "Total de Horas"
            inicio = texto.find('Número de Documento')
            fin = texto.find('Total de Horas')
            
            if inicio == -1 or fin == -1:
                raise ValueError("No se encontró la sección de información del estudiante")
            
            # Extraer la sección
            seccion = texto[inicio:fin].strip()
            
            # Extraer el número de documento (secuencia de 7-10 dígitos)
            match_doc = re.search(r'(\d{7,10})', seccion)
            if not match_doc:
                raise ValueError("No se encontró el número de documento")
            
            identificacion = match_doc.group(1)
            
            # Extraer todo antes del número de documento
            pos_doc = seccion.find(identificacion)
            texto_antes_doc = seccion[:pos_doc].strip()
            
            # Limpiar saltos de línea y espacios múltiples
            texto_limpio = ' '.join(texto_antes_doc.split())
            
            # Dividir en palabras
            palabras = texto_limpio.split()
            
            # Buscar el nombre (últimas 3-5 palabras en mayúsculas antes del documento)
            nombre_palabras = []
            programa_palabras = []
            
            for i, palabra in enumerate(palabras):
                # Las últimas palabras que son mayúsculas son el nombre
                if i >= len(palabras) - 5 and palabra.isupper() and len(palabra) > 1:
                    nombre_palabras.append(palabra)
                elif not nombre_palabras:
                    programa_palabras.append(palabra)
            
            # Si no se detectaron palabras del nombre, usar las últimas 3 palabras
            if not nombre_palabras and len(palabras) >= 3:
                nombre_palabras = palabras[-3:]
                programa_palabras = palabras[:-3]
            
            nombre_completo = ' '.join(nombre_palabras)
            programa = ' '.join(programa_palabras)
            
            # Extraer total de horas y semestre
            patron_horas = r'Total de Horas\s+Ponderación Matriculada\s+Ubicación Semestral\s+(\d+)\s+(\d+)\s+(\d+)'
            match_horas = re.search(patron_horas, texto)
            
            if not match_horas:
                # Intentar patrón alternativo
                patron_alt = r'(\d+)\s+(\d+)\s+(\d+)'
                texto_horas = texto[fin:fin+200]
                match_horas = re.search(patron_alt, texto_horas)
                
                if not match_horas:
                    raise ValueError("No se pudo extraer las horas y semestre")
            
            total_horas = int(match_horas.group(1))
            semestre = int(match_horas.group(3))
            
            return {
                'programa': programa.strip() if programa else "DESCONOCIDO",
                'nombre_completo': nombre_completo.strip() if nombre_completo else "DESCONOCIDO",
                'identificacion': identificacion,
                'total_horas': total_horas,
                'semestre': semestre
            }
            
        except Exception as e:
            raise ValueError(f"No se pudo extraer la información del estudiante: {str(e)}")
    
    def _extraer_docentes(self, texto: str) -> List[Dict]:
        """Extrae la lista de docentes"""
        docentes = []
        
        try:
            # Encontrar la sección de docentes
            inicio = texto.find('Listado de Docentes')
            fin = texto.find('Listado de Recursos', inicio)
            
            if inicio == -1 or fin == -1:
                return docentes
            
            seccion = texto[inicio:fin]
            
            # Dividir en líneas
            lineas = seccion.split('\n')
            
            for linea in lineas:
                linea = linea.strip()
                if not linea or 'Identificación' in linea or 'Nombre del Docente' in linea:
                    continue
                
                # Buscar: número seguido de texto en mayúsculas
                match = re.match(r'^(\d{7,10})\s+([A-ZÁÉÍÓÚÑ\s]+)$', linea)
                if match:
                    identificacion = match.group(1).strip()
                    nombre = match.group(2).strip()
                    
                    docentes.append({
                        'identificacion': identificacion,
                        'nombre': nombre
                    })
        except Exception as e:
            print(f"Error extrayendo docentes: {str(e)}")
        
        return docentes
    
    def _extraer_recursos_fisicos(self, texto: str) -> List[Dict]:
        """Extrae la lista de recursos físicos"""
        recursos = []
        
        try:
            # Encontrar la sección de recursos
            inicio = texto.find('Listado de Recursos Físicos')
            fin = texto.find('Horario - Materia', inicio)
            
            if inicio == -1 or fin == -1:
                return recursos
            
            seccion = texto[inicio:fin]
            
            # Dividir en líneas
            lineas = seccion.split('\n')
            
            for linea in lineas:
                linea = linea.strip()
                if not linea or 'Nomenclatura' in linea or 'Nombre del Espacio' in linea:
                    continue
                
                # Buscar nomenclatura al inicio
                # Formato: XXX-XXXX BLOQUE X Campus/Texto
                match = re.match(r'^([\w-]+)\s+(.+)$', linea)
                if match:
                    nomenclatura = match.group(1).strip()
                    resto = match.group(2).strip()
                    
                    # Buscar patrón BLOQUE
                    match_bloque = re.search(r'(BLOQUE\s+[A-Z0-9]+)', resto)
                    
                    if match_bloque:
                        bloque = match_bloque.group(1).strip()
                        # Todo después del bloque es la localización
                        pos_fin_bloque = resto.find(bloque) + len(bloque)
                        localizacion = resto[pos_fin_bloque:].strip()
                    else:
                        # Si no hay bloque, todo es la localización
                        bloque = "DESCONOCIDO"
                        localizacion = resto
                    
                    if not localizacion:
                        localizacion = "Campus Universitario"
                    
                    recursos.append({
                        'nomenclatura': nomenclatura,
                        'bloque': bloque,
                        'localizacion': localizacion
                    })
        except Exception as e:
            print(f"Error extrayendo recursos: {str(e)}")
        
        return recursos
    
    def _extraer_materias_con_horarios(self, texto: str, docentes: List[Dict], recursos: List[Dict]) -> List[Dict]:
        """Extrae las materias y sus horarios"""
        materias = []
        
        try:
            # Encontrar la sección de horarios
            inicio = texto.find('Horario - Materia')
            if inicio == -1:
                return materias
            
            seccion = texto[inicio:]
            
            # Encontrar todos los códigos de materia (2 letras + 3-4 dígitos)
            patron_codigo = r'\b([A-Z]{2}\d{3,4})\b'
            codigos_encontrados = []
            
            for match in re.finditer(patron_codigo, seccion):
                pos = match.start()
                codigo = match.group(1)
                codigos_encontrados.append((pos, codigo))
            
            # Procesar cada materia
            for i, (pos_codigo, codigo) in enumerate(codigos_encontrados):
                # Determinar el rango de texto para esta materia
                inicio_materia = pos_codigo
                if i + 1 < len(codigos_encontrados):
                    fin_materia = codigos_encontrados[i + 1][0]
                else:
                    fin_materia = len(seccion)
                
                contexto = seccion[inicio_materia:fin_materia]
                
                # Extraer nombre de la materia (líneas en mayúsculas después del código)
                lineas_contexto = contexto.split('\n')
                nombre_partes = []
                grupo = None
                
                for j, linea in enumerate(lineas_contexto[:10]):  # Buscar en las primeras 10 líneas
                    linea = linea.strip()
                    
                    # Buscar grupo
                    if 'Grupo' in linea:
                        match_grupo = re.search(r'Grupo\s*:\s*([\w-]+)', linea)
                        if match_grupo:
                            grupo = match_grupo.group(1).strip()
                        break
                    
                    # Si la línea es mayúsculas y no es el código, es parte del nombre
                    if linea and linea.isupper() and linea != codigo and 'GRUPO' not in linea:
                        nombre_partes.append(linea)
                
                nombre = ' '.join(nombre_partes) if nombre_partes else f"MATERIA {codigo}"
                if not grupo:
                    grupo = "01-CAMPUS"  # Grupo por defecto
                
                # Extraer horarios
                horarios = self._extraer_horarios_de_contexto(contexto)
                
                materias.append({
                    'codigo': codigo,
                    'nombre': nombre,
                    'grupo': grupo,
                    'horarios': horarios
                })
        except Exception as e:
            print(f"Error extrayendo materias: {str(e)}")
        
        return materias
    
    def _extraer_horarios_de_contexto(self, contexto: str) -> List[Dict]:
        """Extrae horarios del contexto de una materia"""
        horarios = []
        
        try:
            # Buscar patrones de hora: HH:MM-HH:MM
            patron_hora = r'(\d{2}):(\d{2})-(\d{2}):(\d{2})'
            
            for match in re.finditer(patron_hora, contexto):
                hora_inicio = f"{match.group(1)}:{match.group(2)}"
                hora_fin = f"{match.group(3)}:{match.group(4)}"
                
                # Extraer contexto alrededor de la hora (siguiente 200 caracteres)
                pos = match.end()
                texto_siguiente = contexto[pos:pos + 200]
                
                # Buscar recurso (nomenclatura con guiones o palabras)
                recurso = None
                # Buscar patrones como: 403-BLQ, 301-INFORMATICA, etc.
                match_recurso = re.search(r'([\w-]+(?:-[\w]+)*)', texto_siguiente)
                if match_recurso:
                    recurso_candidato = match_recurso.group(1).strip()
                    # Verificar que no sea un día de la semana
                    if recurso_candidato not in self.dias_semana:
                        recurso = recurso_candidato
                
                # Buscar ID de docente (7-10 dígitos)
                docente_id = None
                match_docente = re.search(r'(\d{7,10})', texto_siguiente)
                if match_docente:
                    docente_id = match_docente.group(1).strip()
                
                # Determinar el día
                dia = self._determinar_dia_por_posicion(contexto, match.start())
                
                horarios.append({
                    'dia': dia,
                    'hora_inicio': hora_inicio,
                    'hora_fin': hora_fin,
                    'recurso': recurso or '',
                    'docente_id': docente_id or ''
                })
        except Exception as e:
            print(f"Error extrayendo horarios: {str(e)}")
        
        return horarios
    
    def _determinar_dia_por_posicion(self, contexto: str, posicion: int) -> str:
        """Determina el día de la semana basado en la posición en el texto"""
        
        # Buscar hacia atrás para encontrar el día más cercano
        texto_previo = contexto[:posicion]
        
        # Buscar menciones de días
        dias_con_posicion = []
        for dia in self.dias_semana:
            # Buscar todas las ocurrencias del día
            pos = 0
            while True:
                pos = texto_previo.find(dia, pos)
                if pos == -1:
                    break
                dias_con_posicion.append((pos, dia))
                pos += 1
        
        if dias_con_posicion:
            # Ordenar por posición y tomar el más cercano
            dias_con_posicion.sort(reverse=True)
            return dias_con_posicion[0][1]
        
        # Si no encontramos días antes, buscar después
        texto_posterior = contexto[posicion:posicion + 300]
        for dia in self.dias_semana:
            if dia in texto_posterior:
                return dia
        
        # Por defecto, Lunes
        return 'Lunes'
    
    async def procesar_pdf_horario(
        self, 
        file_path: str, 
        identificacion: str
    ) -> HorarioProcesamientoResponse:
        """Procesa el PDF del horario y llena la base de datos"""
        
        # Extraer texto del PDF
        texto = self.extraer_texto_pdf(file_path)
        
        # Parsear la información
        info_horario = self.parsear_horario(texto)
        
        # Verificar que la identificación coincida
        if info_horario['identificacion'] != identificacion:
            raise ValueError(
                f"La identificación en el PDF ({info_horario['identificacion']}) "
                f"no coincide con la proporcionada ({identificacion})"
            )
        
        # Obtener el estudiante
        stmt = select(Estudiante).join(Persona).where(
            Persona.identificacion == identificacion
        )
        result = await self.db.execute(stmt)
        estudiante = result.scalar_one_or_none()
        
        if not estudiante:
            raise ValueError(f"No existe estudiante con identificación {identificacion}")
        
        # Crear o obtener el programa
        programa = await self._crear_o_obtener_programa(info_horario['programa'])
        
        # Determinar periodo académico actual
        fecha_actual = datetime.now()
        anio_actual = fecha_actual.year
        periodo_numero = 1 if fecha_actual.month <= 6 else 2
        
        # Crear o obtener el periodo académico
        periodo = await self._crear_o_obtener_periodo(anio_actual, periodo_numero)
        
        # Crear o actualizar el horario semestral
        horario_semestral = await self._crear_horario_semestral(
            estudiante.id_estudiante,
            periodo.id_periodo,
            info_horario['semestre']
        )
        
        # Procesar docentes
        docentes_procesados = []
        docentes_map = {}
        for doc_info in info_horario['docentes']:
            docente = await self._crear_o_obtener_docente(doc_info)
            docentes_map[doc_info['identificacion']] = docente
            docentes_procesados.append(DocenteProcesamientoInfo(
                identificacion=doc_info['identificacion'],
                nombre=doc_info['nombre']
            ))
        
        # Procesar recursos físicos
        recursos_procesados = []
        recursos_map = {}
        for rec_info in info_horario['recursos']:
            recurso = await self._crear_o_obtener_recurso(rec_info)
            recursos_map[rec_info['nomenclatura']] = recurso
            recursos_procesados.append(RecursoFisicoProcesamientoInfo(
                nomenclatura=rec_info['nomenclatura'],
                bloque=rec_info['bloque'],
                localizacion=rec_info['localizacion']
            ))
        
        # Procesar materias y detalles de horario
        materias_procesadas = []
        total_clases = 0
        
        for mat_info in info_horario['materias']:
            materia = await self._crear_o_obtener_materia(
                mat_info,
                programa.id_programa
            )
            
            clases_materia = 0
            for horario in mat_info.get('horarios', []):
                # Buscar docente
                docente = docentes_map.get(horario['docente_id'])
                
                # Buscar recurso
                recurso = self._buscar_recurso_por_nombre(horario['recurso'], recursos_map)
                
                await self._crear_detalle_horario(
                    horario,
                    materia.id_materia,
                    docente.id_docente if docente else None,
                    recurso.id_recurso_fisico if recurso else None,
                    horario_semestral.id_horario_semestral
                )
                clases_materia += 1
                total_clases += 1
            
            materias_procesadas.append(MateriaProcesamientoInfo(
                codigo=mat_info['codigo'],
                nombre=mat_info['nombre'],
                grupo=mat_info['grupo'],
                clases_registradas=clases_materia
            ))
        
        await self.db.commit()
        
        return HorarioProcesamientoResponse(
            mensaje="Horario procesado exitosamente",
            identificacion_estudiante=identificacion,
            periodo_academico=f"{periodo.anio}-{periodo.periodo}",
            semestre=info_horario['semestre'],
            total_horas=info_horario['total_horas'],
            materias_procesadas=materias_procesadas,
            docentes_procesados=docentes_procesados,
            recursos_fisicos_procesados=recursos_procesados,
            clases_registradas=total_clases
        )
    
    def _buscar_recurso_por_nombre(self, nombre_buscado: str, recursos_map: Dict) -> Optional[RecursoFisico]:
        """Busca un recurso por similitud de nombre"""
        if not nombre_buscado:
            return None
        
        nombre_buscado_limpio = nombre_buscado.replace('\n', '').replace('-', '').lower().strip()
        
        # Búsqueda exacta primero
        for nomenclatura, recurso in recursos_map.items():
            if nomenclatura.lower() == nombre_buscado.lower():
                return recurso
        
        # Búsqueda parcial
        for nomenclatura, recurso in recursos_map.items():
            nomenclatura_limpia = nomenclatura.replace('-', '').lower()
            if nomenclatura_limpia in nombre_buscado_limpio or nombre_buscado_limpio in nomenclatura_limpia:
                return recurso
        
        return None
    
    async def _crear_o_obtener_programa(self, nombre_programa: str) -> Programa:
        """Crea o obtiene un programa académico"""
        stmt = select(Programa).where(Programa.nombre == nombre_programa)
        result = await self.db.execute(stmt)
        programa = result.scalar_one_or_none()
        
        if not programa:
            # Crear facultad por defecto
            stmt_facultad = select(Facultad).where(Facultad.nombre == "Facultad de Ingeniería")
            result_facultad = await self.db.execute(stmt_facultad)
            facultad = result_facultad.scalar_one_or_none()
            
            if not facultad:
                facultad = Facultad(nombre="Facultad de Ingeniería")
                self.db.add(facultad)
                await self.db.flush()
            
            programa = Programa(
                nombre=nombre_programa,
                id_facultad=facultad.id_facultad
            )
            self.db.add(programa)
            await self.db.flush()
        
        return programa
    
    async def _crear_o_obtener_periodo(self, anio: int, periodo: int) -> PeriodoAcademico:
        """Crea o obtiene un periodo académico"""
        stmt = select(PeriodoAcademico).where(
            PeriodoAcademico.anio == anio,
            PeriodoAcademico.periodo == periodo
        )
        result = await self.db.execute(stmt)
        periodo_academico = result.scalar_one_or_none()
        
        if not periodo_academico:
            periodo_academico = PeriodoAcademico(anio=anio, periodo=periodo)
            self.db.add(periodo_academico)
            await self.db.flush()
        
        return periodo_academico
    
    async def _crear_horario_semestral(
        self, 
        id_estudiante: int, 
        id_periodo: int, 
        semestre: int
    ) -> HorarioSemestral:
        """Crea o actualiza un horario semestral"""
        stmt = select(HorarioSemestral).where(
            HorarioSemestral.id_estudiante == id_estudiante,
            HorarioSemestral.id_periodo == id_periodo
        )
        result = await self.db.execute(stmt)
        horario_existente = result.scalar_one_or_none()
        
        if horario_existente:
            horario_existente.semestre = semestre
            await self.db.flush()
            return horario_existente
        
        horario = HorarioSemestral(
            semestre=semestre,
            id_periodo=id_periodo,
            id_estudiante=id_estudiante
        )
        self.db.add(horario)
        await self.db.flush()
        return horario
    
    async def _crear_o_obtener_docente(self, doc_info: Dict) -> Docente:
        """Crea o obtiene un docente"""
        stmt = select(Persona).where(
            Persona.identificacion == doc_info['identificacion']
        )
        result = await self.db.execute(stmt)
        persona = result.scalar_one_or_none()
        
        if not persona:
            # Separar nombres y apellidos
            partes = doc_info['nombre'].strip().split()
            
            if len(partes) >= 3:
                nombres = ' '.join(partes[:-2])
                primer_apellido = partes[-2]
                segundo_apellido = partes[-1]
            elif len(partes) == 2:
                nombres = partes[0]
                primer_apellido = partes[1]
                segundo_apellido = None
            else:
                nombres = doc_info['nombre']
                primer_apellido = ""
                segundo_apellido = None
            
            persona = Persona(
                tipo_documento="CC",
                identificacion=doc_info['identificacion'],
                nombres=nombres,
                primer_apellido=primer_apellido,
                segundo_apellido=segundo_apellido
            )
            self.db.add(persona)
            await self.db.flush()
        
        stmt_docente = select(Docente).where(
            Docente.id_persona == persona.id_persona
        )
        result_docente = await self.db.execute(stmt_docente)
        docente = result_docente.scalar_one_or_none()
        
        if not docente:
            docente = Docente(id_persona=persona.id_persona)
            self.db.add(docente)
            await self.db.flush()
        
        return docente
    
    async def _crear_o_obtener_recurso(self, rec_info: Dict) -> RecursoFisico:
        """Crea o obtiene un recurso físico"""
        stmt = select(RecursoFisico).where(
            RecursoFisico.nomenclatura == rec_info['nomenclatura']
        )
        result = await self.db.execute(stmt)
        recurso = result.scalar_one_or_none()
        
        if not recurso:
            recurso = RecursoFisico(
                nomenclatura=rec_info['nomenclatura'],
                bloque=rec_info['bloque'],
                localizacion=rec_info['localizacion']
            )
            self.db.add(recurso)
            await self.db.flush()
        
        return recurso
    
    async def _crear_o_obtener_materia(
        self, 
        mat_info: Dict, 
        id_programa: int
    ) -> Materia:
        """Crea o obtiene una materia"""
        stmt = select(Materia).where(
            Materia.codigo == mat_info['codigo'],
            Materia.grupo == mat_info['grupo']
        )
        result = await self.db.execute(stmt)
        materia = result.scalar_one_or_none()
        
        if not materia:
            materia = Materia(
                codigo=mat_info['codigo'],
                nombre=mat_info['nombre'],
                grupo=mat_info['grupo'],
                id_programa=id_programa
            )
            self.db.add(materia)
            await self.db.flush()
        
        return materia
    
    async def _crear_detalle_horario(
        self,
        horario_info: Dict,
        id_materia: int,
        id_docente: Optional[int],
        id_recurso_fisico: Optional[int],
        id_horario_semestral: int
    ) -> DetalleHorario:
        """Crea un detalle de horario"""
        
        try:
            hora_inicio_parts = horario_info['hora_inicio'].split(':')
            hora_fin_parts = horario_info['hora_fin'].split(':')
            
            hora_inicio = time(int(hora_inicio_parts[0]), int(hora_inicio_parts[1]))
            hora_fin = time(int(hora_fin_parts[0]), int(hora_fin_parts[1]))
        except (ValueError, IndexError) as e:
            raise ValueError(f"Error al parsear horas: {str(e)}")
        
        detalle = DetalleHorario(
            dia=horario_info['dia'],
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
            id_materia=id_materia,
            id_docente=id_docente,
            id_recurso_fisico=id_recurso_fisico,
            id_horario_semestral=id_horario_semestral
        )
        
        self.db.add(detalle)
        await self.db.flush()
        
        return detalle