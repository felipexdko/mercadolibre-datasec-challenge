# Mercado Libre DataSec Technical Challenge  
## Enfoque Master en Ciberseguridad + Secure Development

---

# 🧠 Prompt Maestro para IDE Agéntico

Actúa como un **Senior Software Engineer + Cybersecurity Architect (Master en Ciberseguridad)**.

Debes resolver el *Mercado Libre DataSec Technical Challenge* cumpliendo estrictamente:

---

## 🎯 Objetivos Generales

1. Cumplir EXACTAMENTE las firmas de funciones especificadas.
2. Usar Python 3 (especificar versión en comentarios).
3. Aplicar:

   - Secure by Design  
   - Clean Code  
   - Programación defensiva  
   - Validación estricta de inputs  
   - Manejo robusto de excepciones  
   - Bajo acoplamiento y alta cohesión  
   - Principio de Responsabilidad Única (SRP)  
   - Principio Fail-Safe Defaults  
   - Sanitización de entradas externas  
   - Manejo seguro de requests HTTP  
   - Protección ante edge cases  

4. NO romper las firmas requeridas.
5. No alterar comportamiento esperado.
6. Documentar decisiones técnicas relevantes.

---

## 📁 Estructura esperada del repositorio
```
/mercadolibre-datasec-challenge
│
├── solution_minesweeper.py
├── solution_best_in_genre.py
├── applicant_query.sql
├── solution_summarizer.go
└── README.md


---

# 🔹 1️⃣ solution_minesweeper.py

## Enfoque Seguro Requerido

- Validar:
  - Que `board` sea lista
  - Que sea matriz rectangular
  - Que solo contenga 0 o 1
  - Que no esté vacía
- Evitar `IndexError`
- No modificar el input original (inmutabilidad defensiva)
- Manejar casos borde:
  - Matriz 1x1
  - Todo minas
  - Sin minas
- Complejidad O(n*m)
- No usar librerías innecesarias

## Seguridad Aplicada

- Validación estricta de tipos
- Early return ante datos inválidos
- Mensajes de error claros
- No suposiciones implícitas

---

# 🔹 2️⃣ solution_best_in_genre.py

## Riesgos de Seguridad a Cubrir

- Input injection (genre)
- Fallos de red
- Timeouts
- JSON malformado
- Datos incompletos
- Paginación infinita
- Falta de rating
- Valores null

## Requisitos Técnicos

- Usar `requests`
- Timeout explícito
- Validar status code
- Manejar:
  - `ConnectionError`
  - `Timeout`
  - `HTTPError`
  - `JSONDecodeError`
- Sanitizar y normalizar género (case-insensitive)
- Evitar DoS por paginación infinita
- Manejar empate alfabético correctamente

## Seguridad Aplicada

- No confiar en la API
- Validar estructura JSON
- Manejar campos faltantes
- Evitar uso de `eval` o parseos inseguros
- No exponer errores internos sensibles

---

# 🔹 3️⃣ applicant_query.sql

## Seguridad Aplicada

- Uso correcto de JOINs
- Evitar subconsultas innecesarias
- No usar `SELECT *`
- Evitar ambigüedades
- Agrupar correctamente
- Ordenar DESC
- Alias claros
- Manejo correcto de conteo

## Buenas Prácticas

- Legibilidad
- Performance
- Claridad
- Nombres descriptivos
- Estructura limpia

---

# 🔹 4️⃣ solution_summarizer.go

## Nivel Senior + Secure CLI

### Riesgos a Mitigar

- Path traversal
- Archivo inexistente
- Archivo gigante (memory overflow)
- Input inválido
- API caída
- Timeout
- JSON malformado
- Rate limiting
- Exposición de stacktrace

## Requisitos

- Go 1.21+ (especificar versión en comentarios)
- `flag` package o `cobra`
- Validar:
  - Que el archivo exista
  - Que el summary type sea válido
- Limitar tamaño máximo de archivo
- Timeout HTTP
- Manejo robusto de errores
- No hardcodear secretos
- Output limpio en stdout

## Seguridad Aplicada

- Validar argumentos antes de ejecutar
- Sanitizar prompt
- Manejar códigos HTTP != 200
- Validar estructura de respuesta JSON
- Manejo explícito de errores

---

# 📜 README.md

Debe incluir:

- Versión Python
- Versión Go
- Cómo ejecutar cada solución
- Decisiones de seguridad tomadas
- Posibles mejoras futuras

---

# 📌 Reglas Obligatorias

- Código claro y profesional
- Docstrings completos
- Comentarios relevantes pero no redundantes
- Manejo explícito de excepciones
- Sin prints innecesarios
- Sin debug leftovers
- Sin código muerto
- Cumplir exactamente las firmas pedidas

---

# 🧭 Plan de Trabajo para IDE Agéntico

---

## 🔎 FASE 1 — Análisis

1. Leer completamente el challenge.
2. Extraer firmas obligatorias.
3. Definir contratos de cada función.
4. Identificar riesgos de seguridad por cada reto.
5. Definir validaciones necesarias.

---

## 🧱 FASE 2 — Diseño Técnico

Para cada reto:

1. Definir estructura interna.
2. Separar lógica en funciones privadas cuando aplique.
3. Diseñar manejo de errores.
4. Definir estructura de validaciones.
5. Definir tests mentales de edge cases.

---

## 🧩 FASE 3 — Implementación por Módulos

### Paso 1 — Minesweeper

- Implementar validaciones
- Implementar conteo seguro
- Probar:
  - Caso ejemplo
  - Matriz 1x1
  - Todo minas
  - Sin minas

---

### Paso 2 — REST API

- Implementar cliente HTTP con timeout
- Implementar loop de paginación seguro
- Implementar normalización de género
- Implementar desempate alfabético
- Probar:
  - Género inexistente
  - Empates
  - API caída

---

### Paso 3 — SQL

- Diseñar JOIN correcto
- Implementar GROUP BY
- Probar mentalmente con sample data

---

### Paso 4 — Go CLI

- Implementar parsing flags
- Validar archivo
- Limitar tamaño
- Implementar cliente HTTP con timeout
- Manejo robusto de errores
- Testear:
  - Archivo inexistente
  - Tipo inválido
  - API caída

---

## 🔐 FASE 4 — Hardening

1. Revisar posibles:
   - IndexError
   - Nil pointer
   - Panic en Go
   - KeyError
2. Validar que no haya:
   - Hardcoded secrets
   - Logs sensibles
3. Revisar manejo de errores centralizado.
4. Verificar que no se modifiquen inputs originales.
5. Revisar complejidad algorítmica.

---

## 🧪 FASE 5 — Validación Final

- Confirmar firmas EXACTAS
- Confirmar nombres de archivos EXACTOS
- Confirmar tipos de retorno
- Confirmar orden de resultados SQL
- Confirmar CLI funciona con ejemplos dados

---

# 🧠 Nivel de Evaluación que Proyecta

Este enfoque comunica:

- Mentalidad de seguridad ofensiva/defensiva
- Madurez arquitectónica
- Experiencia en producción real
- Pensamiento estructurado
- Ingeniería senior
- Capacidad de diseño y no solo de codeo