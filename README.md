# Mercado Libre DataSec — Technical Challenge

Soluciones del challenge técnico de DataSec: cuatro ejercicios implementados con enfoque **Secure by Design**, Clean Code y programación defensiva.

**Repositorio:** [https://github.com/felipexdko/mercadolibre-datasec-challenge](https://github.com/felipexdko/mercadolibre-datasec-challenge)

---

## Índice

- [Requisitos e inicio rápido](#requisitos-e-inicio-rápido)
- [Arquitectura del proyecto](#arquitectura-del-proyecto)
- [Ejercicio 1: Minesweeper](#ejercicio-1-minesweeper)
- [Ejercicio 2: Best TV Show in Genre](#ejercicio-2-best-tv-show-in-genre)
- [Ejercicio 3: SQL — Reporte de fallos](#ejercicio-3-sql--reporte-de-fallos)
- [Ejercicio 4: Summarizer CLI (Go + GenAI)](#ejercicio-4-summarizer-cli-go--genai)
- [Pruebas rápidas (cheatsheet)](#pruebas-rápidas-cheatsheet)
- [Consideraciones y seguridad](#consideraciones-y-seguridad)

---

## Requisitos e inicio rápido


| Dependencia | Versión | Uso                                |
| ----------- | ------- | ---------------------------------- |
| **Python**  | 3.11+   | Ejercicios 1, 2 y script SQL local |
| **Go**      | 1.21+   | Ejercicio 4 (Summarizer CLI)       |
| **pip**     | —       | `requests` para el ejercicio 2     |


### Inicio en 3 pasos

**Importante:** Todos los comandos de este README deben ejecutarse **desde la carpeta del proyecto** (donde están `solution_minesweeper.py`, `solution_summarizer.go`, etc.). Si ejecutas desde otra carpeta (por ejemplo `C:\WINDOWS\system32`), obtendrás "file not found".

```bash
# 1. Clonar y entrar al repo
git clone https://github.com/felipexdko/mercadolibre-datasec-challenge.git
cd mercadolibre-datasec-challenge

# 2. Dependencias Python (solo para ejercicio 2)
pip install requests

# 3. Probar cada ejercicio (ver secciones siguientes)
python -c "from solution_minesweeper import count_neighbouring_mines; print(count_neighbouring_mines([[0,1],[1,0]]))"
python -c "from solution_best_in_genre import bestInGenre; print(bestInGenre('Action'))"
python ejecutar_sql_local.py
# Ejercicio 4: ver sección "Ejercicio 4" más abajo (primero cd al proyecto, luego go run...)
```

**Si usas Git Bash (MINGW64) y la ruta tiene espacios** (ej. `D:\challenge MELI\...`), entra al repo con comillas y ejecuta desde ahí:

```bash
cd "/d/challenge MELI/mercadolibre-datasec-challenge"
python solution_minesweeper.py
```

O usa el script que localiza la carpeta solo: `bash ejecutar_minesweeper.sh`

---

## Arquitectura del proyecto

```mermaid
flowchart TB
    subgraph repo["Mercado Libre DataSec Challenge"]
        subgraph ej1["Ejercicio 1"]
            M["Minesweeper<br/><i>solution_minesweeper.py</i><br/>Python · board → result<br/>matriz 0/1"]
        end
        subgraph ej2["Ejercicio 2"]
            B["Best in Genre<br/><i>solution_best_in_genre.py</i><br/>Python + HTTP · genre → nombre serie<br/>API paginada · secuencial (default); concurrencia opt-in (FF)"]
        end
        subgraph ej3["Ejercicio 3"]
            Q["SQL Report<br/><i>applicant_query.sql</i><br/>schema + query → failures"]
            L["run_sql_local.py<br/>SQLite en memoria<br/>datos de ejemplo"]
        end
        subgraph ej4["Ejercicio 4"]
            G["Summarizer CLI<br/><i>solution_summarizer.go</i><br/>Go · file + type → resumen"]
        end
    end

    subgraph externos["Servicios externos"]
        API["JSON Mock API<br/>tvseries<br/>HackerRank"]
        HF["HuggingFace<br/>Inference API"]
    end

    B -->|GET paginado| API
    G -->|POST texto| HF
    Q -.->|ejecuta query| L
```



### Estructura de archivos

```
mercadolibre-datasec-challenge/
├── solution_minesweeper.py   # Ejercicio 1: conteo de minas adyacentes
├── solution_best_in_genre.py # Ejercicio 2: mejor serie por género (REST API)
├── applicant_query.sql       # Ejercicio 3: consulta SQL (entregable)
├── ejecutar_sql_local.py     # Ejecuta applicant_query.sql con SQLite en memoria
├── ejecutar_minesweeper.sh   # Bash: ejecuta Minesweeper desde la carpeta del repo (rutas con espacios)
├── solution_summarizer.go    # Ejercicio 4: CLI resumidor con GenAI
├── Challenge.md              # Enunciado / guía del challenge
└── README.md
```

---

## Ejercicio 1: Minesweeper

### Qué hace

Dada una matriz que representa un tablero de Buscaminas (0 = vacío, 1 = mina), devuelve otra matriz donde cada celda tiene el **número de minas adyacentes** (0–8) o **9** si la celda es una mina.

### Flujo de alto nivel

```mermaid
flowchart LR
    A[board 2D] --> B[Validar tipo y forma]
    B --> C[¿Válido?]
    C -->|No| D[ValueError]
    C -->|Sí| E[Recorrer celdas]
    E --> F[Celda = mina?]
    F -->|Sí| G[Escribir 9]
    F -->|No| H[Contar vecinos mina]
    H --> I[Escribir 0-8]
    G --> J[result]
    I --> J
```



### Cómo ejecutarlo

**Desde código (recomendado):**

```python
from solution_minesweeper import count_neighbouring_mines

board = [
    [0, 1, 0, 0],
    [0, 0, 1, 0],
    [0, 1, 0, 1],
    [1, 1, 0, 0]
]
result = count_neighbouring_mines(board)
# [[1, 9, 2, 1], [2, 3, 9, 2], [3, 9, 4, 9], [9, 9, 3, 1]]
```

**Desde terminal:**

```bash
python -c "from solution_minesweeper import count_neighbouring_mines; print(count_neighbouring_mines([[0,1,0,0],[0,0,1,0],[0,1,0,1],[1,1,0,0]]))"
```

**Si Bash no encuentra el módulo** (p. ej. ruta con espacios en Git Bash): entra a la carpeta del repo con comillas y ejecuta el archivo directamente, o usa el script auxiliar:

```bash
cd "/d/challenge MELI/mercadolibre-datasec-challenge"   # ajusta la unidad y ruta si es otro disco
python solution_minesweeper.py
# o desde cualquier sitio:
bash ejecutar_minesweeper.sh
```

### Cómo probarlo

- **Entrada válida:** matriz rectangular de 0 y 1 → salida con 0–8 o 9 por celda.
- **Entrada inválida:** lista vacía, no rectangular, valores distintos de 0/1 → `ValueError` con mensaje claro.

---

## Ejercicio 2: Best TV Show in Genre

### Qué hace

Dado un **género** (ej. `Action`, `Comedy`), consulta la API paginada de series, filtra por género (case-insensitive, coma-separado) y devuelve el **nombre de la serie con mayor `imdb_rating`**. En empate, devuelve el nombre **alfabéticamente menor**. Por defecto el fetcheo es **secuencial** (prevalece la seguridad); la concurrencia se puede activar como feature flag cuando se requiera mejor tiempo.

### Flujo de alto nivel

Flujo por defecto (secuencial): una página tras otra. Existe variante paralela activable con `CONCURRENT_FETCH = True`.

```mermaid
flowchart TD
    A[genre] --> B[Sanitizar género]
    B --> C[page = 1]
    C --> D[GET /api/tvseries?page=N]
    D --> E{HTTP OK?}
    E -->|No| F[RuntimeError]
    E -->|Sí| G[Parsear JSON]
    G --> H[Para cada show en data]
    H --> I[¿Género coincide?]
    I -->|Sí| J[¿rating > best? o empate y name < best?]
    J -->|Sí| K[Actualizar best]
    K --> L[¿Más páginas?]
    I -->|No| L
    L -->|Sí| C
    L -->|No| M[Devolver best_name]
```



### API utilizada


| Concepto   | Valor                                          |
| ---------- | ---------------------------------------------- |
| Base URL   | `https://jsonmock.hackerrank.com/api/tvseries` |
| Paginación | `?page={num}` (entero)                         |
| Respuesta  | `{ "data": [ {...} ], "total_pages": N }`      |


### Cómo ejecutarlo

```bash
pip install requests
python -c "from solution_best_in_genre import bestInGenre; print(bestInGenre('Action'))"
# Ejemplo salida: Game of Thrones
```

### Probar la API con cURL

```bash
# Primera página (listado de series)
curl -s "https://jsonmock.hackerrank.com/api/tvseries?page=1"

# Con timeout y solo ver estructura
curl -s --max-time 10 "https://jsonmock.hackerrank.com/api/tvseries?page=1" | head -c 500
```

Ejemplo de fragmento de respuesta:

```json
{
  "page": 1,
  "per_page": 10,
  "total": 100,
  "total_pages": 10,
  "data": [
    {
      "name": "Game of Thrones",
      "genre": "Action, Adventure, Drama",
      "imdb_rating": 9.3,
      ...
    }
  ]
}
```

La solución recorre todas las páginas (con límite interno anti-DoS), filtra por género y aplica el criterio de rating y desempate. **Por defecto el fetcheo es secuencial** (seguridad); para mejor tiempo se puede activar concurrencia como feature flag.

### Concurrencia (opt-in, tipo feature flag)

**¿Se puede usar concurrencia?** Sí, como **alternativa opt-in**: en el módulo se pone `CONCURRENT_FETCH = True` (como un feature flag) cuando se requiera mejor tiempo; por defecto está desactivada (prevalece la seguridad).

**Qué dice el Challenge.md:** pide *loop de paginación seguro* y *evitar DoS por paginación infinita*. **Secuencial es el default** (alineado con el challenge); concurrencia acotada es opcional.

**Qué influye:**


| Aspecto            | Secuencial (default) | Con concurrencia (opt-in, FF)                 |
| ------------------ | -------------------- | --------------------------------------------- |
| Comportamiento     | Mismo resultado      | Mismo resultado                               |
| Velocidad          | Una página tras otra | Varias páginas en paralelo (mejor tiempo)     |
| Carga sobre la API | Mínima               | Acotada con `MAX_CONCURRENT_REQUESTS` (ej. 5) |
| Complejidad        | Más simple           | ThreadPoolExecutor                            |


Para activar concurrencia cuando se requiera mejor tiempo: en `solution_best_in_genre.py` poner `CONCURRENT_FETCH = True`. La firma se mantiene exacta: `bestInGenre(genre: str) -> str`.

### Seguridad: ¿secuencial o concurrencia?


| Qué pide el challenge                                 | Detalle                                                                                                            |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| **Evitar DoS por paginación infinita**                | Límite de páginas (`MAX_PAGES`). No dice “secuencial sí o sí”.                                                     |
| **Loop de paginación seguro**                         | Guía de implementación: un loop controlado. La opción más conservadora es **una petición tras otra** (secuencial). |
| **Timeouts, validar respuesta, no confiar en la API** | Aplican igual con secuencial o con concurrencia acotada.                                                           |


**Desde el punto de vista de seguridad:**

- **Secuencial (`CONCURRENT_FETCH = False`, default):** Sin ráfaga de requests; carga mínima sobre la API; no dispara rate limits; alineado con la lectura más estricta de “loop de paginación seguro”. **Es el comportamiento por defecto.**
- **Concurrencia acotada (`CONCURRENT_FETCH = True`):** Activable como feature flag cuando se requiera mejor tiempo. Sigue respetando `MAX_PAGES` y `MAX_CONCURRENT_REQUESTS`; viable desde seguridad si se acepta mayor carga por unidad de tiempo.

**Resumen:** Prevalece la seguridad: **secuencial por defecto**. La concurrencia es una **alternativa opt-in** (tipo FF) cuando se requiera mejor tiempo.

---

## Ejercicio 3: SQL — Reporte de fallos

### Qué hace

Para el sistema de anuncios **HackerAd**, devuelve los **clientes con más de 3 eventos de fallo** (`status = 'failure'`) en sus campañas, con el **número de fallos** por cliente, ordenado de mayor a menor.

### Modelo de datos (alto nivel)

```mermaid
erDiagram
    customers ||--o{ campaigns : "tiene"
    campaigns ||--o{ events : "tiene"
    customers {
        int id PK
        string first_name
        string last_name
    }
    campaigns {
        int id PK
        int customer_id FK
        string name
    }
    events {
        string dt
        int campaign_id FK
        string status
    }
```



### Cómo ejecutarlo

**En HackerRank / motor del challenge:** pegar el contenido de `applicant_query.sql` en el editor SQL.

**En local (SQLite en memoria con datos de ejemplo):**

```bash
python run_sql_local.py
```

Salida esperada con los datos del enunciado:

```
customer          failures
------------------------------
Whitney Ferrero   6
```

### Lógica de la consulta

1. `JOIN` de `customers` → `campaigns` → `events`.
2. Filtrar solo eventos con `status = 'failure'`.
3. `GROUP BY` cliente y `COUNT` de eventos de fallo.
4. `HAVING COUNT(...) > 3`.
5. `ORDER BY failures DESC`.

---

## Ejercicio 4: Summarizer CLI (Go + GenAI)

### Qué hace

CLI en Go que **resume un archivo de texto** usando la API de **HuggingFace** (Router API, chat completions). Acepta:

- **Entrada:** ruta al archivo (`--input` o argumento posicional).
- **Tipo de resumen:** `short` (1–2 frases), `medium` (párrafo), `bullet` (viñetas).

El resumen se imprime por **stdout**.

### Criterios de evaluación cubiertos


| Criterio                                      | Cómo se cumple en `solution_summarizer.go`                                                                                                                                                       |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Corrección del análisis de argumentos CLI** | `parseFlags`: soporta `--input`, `-input`, `--type`, `-t` y argumento posicional; valida tipo (short/medium/bullet) y archivo obligatorio; default `medium`.                                     |
| **Uso adecuado del cliente HTTP Go**          | `http.Client` con timeout; `NewRequest`, headers `Content-Type` y `Authorization`; `Do`, comprobación de status, lectura de cuerpo y manejo de errores.                                          |
| **Ingeniería de indicaciones**                | `buildPrompt` construye una instrucción distinta según el tipo: short (1–2 frases), medium (un párrafo), bullet (lista con formato); esa instrucción + texto se envían en `messages[0].content`. |
| **Manejo de errores y claridad**              | Errores con contexto (`fmt.Errorf` y `%w`); validación de archivo (existencia, tamaño, vacío); mensajes claros en stderr; tratamiento explícito de 403 y respuestas inválidas.                   |
| **Documentación/comentarios**                 | Cabecera con versión Go y criterios; comentarios en constantes, `parseFlags`, `buildPrompt`, `callSummarizationAPI` y flujo de respuesta.                                                        |


### Flujo de alto nivel

```mermaid
flowchart TD
    A[CLI args] --> B["Parsear --input / posicional y --type / -t"]
    B --> C["Validar tipo: short, medium, bullet"]
    C --> D[Resolver ruta absoluta]
    D --> E["¿Existe y es archivo?"]
    E -->|No| F[Error claro]
    E -->|Sí| G["Tamaño <= 1 MiB?"]
    G -->|No| F
    G -->|Sí| H[Leer contenido]
    H --> I[Construir prompt según tipo]
    I --> J["POST HuggingFace /models/..."]
    J --> K{"Status 200?"}
    K -->|No| F
    K -->|Sí| L[Extraer summary_text]
    L --> M[Imprimir por stdout]
```



### Requisitos

- **Go 1.21+** instalado.
- **Token HuggingFace:** variable de entorno `HF_TOKEN` o `HUGGINGFACE_HUB_TOKEN` (no se usa ningún secreto en el código).

Obtener token: [HuggingFace Settings → Access Tokens](https://huggingface.co/settings/tokens).

**Si obtienes HTTP 403 ("This authentication method does not have sufficient permissions to call Inference Providers"):** el token debe ser **fine-grained** (granular) y tener el permiso **"Make calls to Inference Providers"** (o "Inference Providers"). Los tokens clásicos tipo "read" o "write" no bastan. Pasos: [Crear token](https://huggingface.co/settings/tokens/new) → elegir **Fine-grained** → marcar **"Make calls to Inference Providers"** (o "Inference" / permisos de inferencia) → crear y usar ese token en `HF_TOKEN`.

**Nota:** La API antigua (`api-inference.huggingface.co`) devuelve HTTP 410 (deprecada). El código usa el **Router API** en `https://router.huggingface.co/v1/chat/completions` con formato compatible OpenAI (modelo + messages). Si en el futuro cambia la URL o el modelo, revisa la [documentación de HuggingFace](https://huggingface.co/docs/inference-providers).

### Seguridad: consumo del token (buenas prácticas)

El token de HuggingFace **no debe quedar quemado en el código** ni en el repositorio. En este proyecto se aplican estas prácticas:

- **Solo variable de entorno:** el código lee el token únicamente desde `HF_TOKEN` o `HUGGINGFACE_HUB_TOKEN`; no hay constantes ni strings con el token en el código.
- **No commitear secretos:** no subas el token a Git. Configúralo en tu máquina (por ejemplo `$env:HF_TOKEN = "..."` en la sesión) o en un archivo `.env` local.
- `**.env` en .gitignore:** si usas un archivo `.env` para definir `HF_TOKEN`, ese archivo está en `.gitignore` y no se incluirá en el repositorio.
- **Rotar si se filtra:** si en algún momento el token llegara a exponerse, revócalo en [HuggingFace → Settings → Access Tokens](https://huggingface.co/settings/tokens) y genera uno nuevo.

Para ejecutar el ejercicio 4, configura el token en la sesión de la terminal (ver pasos más abajo) o exporta la variable en tu perfil; no lo pegues dentro de los archivos del repo.

### Dónde ejecutar

Los comandos del ejercicio 4 **tienen que ejecutarse desde la carpeta del proyecto** (la que contiene `solution_summarizer.go`). Si abres PowerShell o una terminal en otra ruta (por ejemplo `C:\WINDOWS\system32`), verás *"The system cannot find the file specified"*. Primero entra a la carpeta del repo.

### Cómo ejecutarlo (paso a paso)

**Paso 1 — Abrir terminal y entrar a la carpeta del proyecto**

En PowerShell (o CMD):

```powershell
# Si el repo está en D: en una carpeta con espacios, por ejemplo "challenge MELI":
cd "D:\challenge MELI\mercadolibre-datasec-challenge"

# Si clonaste en tu usuario:
cd "$env:USERPROFILE\mercadolibre-datasec-challenge"
```

Comprueba que estás en el lugar correcto (debe listar `solution_summarizer.go`):

```powershell
dir solution_summarizer.go
```

**Paso 2 — Crear un archivo de texto de prueba** (si aún no tienes uno)

```powershell
Set-Content -Path article.txt -Value "Your long text here. Several sentences. More content for the summarizer to work with."
```

**Paso 3 — Configurar el token de HuggingFace**

```powershell
$env:HF_TOKEN = "hf_tu_token_aqui"
```

(Sustituye `hf_tu_token_aqui` por tu token real. Debe ser un token **fine-grained** con permiso **"Make calls to Inference Providers"** para evitar 403.)

**Paso 4 — Ejecutar el summarizer**

```powershell
go run solution_summarizer.go --input article.txt --type bullet
```

Otras formas válidas:

```powershell
go run solution_summarizer.go -t short article.txt
go run solution_summarizer.go --input article.txt --type medium
```

**Resumen en una sola ventana (PowerShell, ya dentro de la carpeta del proyecto):**

```powershell
cd "D:\challenge MELI\mercadolibre-datasec-challenge"
$env:HF_TOKEN = "hf_tu_token"
go run solution_summarizer.go --input article.txt --type bullet
```

### Cómo probarlo

- **Con cada tipo de resumen:** repite el Paso 4 cambiando `--type` a `short`, `medium` o `bullet`.
- **Casos de error** (deben devolver mensaje claro y código de salida distinto de 0):
  - Archivo inexistente (ej. `--input noexiste.txt`).
  - Tipo inválido (ej. `--type invalido`).
  - Sin `HF_TOKEN` o token inválido.
  - Archivo vacío o demasiado grande (> 1 MiB).

---

## Pruebas rápidas (cheatsheet)


| Ejercicio           | Comando / acción                                                                                                        |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| **1 Minesweeper**   | `python -c "from solution_minesweeper import count_neighbouring_mines; print(count_neighbouring_mines([[0,1],[1,0]]))"` |
| **2 Best in Genre** | `pip install requests && python -c "from solution_best_in_genre import bestInGenre; print(bestInGenre('Action'))"`      |
| **2 API con curl**  | `curl -s "https://jsonmock.hackerrank.com/api/tvseries?page=1"`                                                         |
| **3 SQL local**     | `python run_sql_local.py`                                                                                               |
| **4 Summarizer**    | `$env:HF_TOKEN='hf_xxx'; go run solution_summarizer.go --input article.txt -t short`                                    |


---

## Consideraciones y seguridad

### Versiones

- **Python:** 3.11+ (indicado en comentarios en los `.py`).
- **Go:** 1.21+ (indicado en comentarios en `solution_summarizer.go`).

### Decisiones de seguridad por ejercicio


| Ejercicio         | Medidas                                                                                                                                                                                                                                                            |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Minesweeper**   | Validación estricta de tipo y forma; solo 0/1; no modificar input; límites explícitos para evitar `IndexError`.                                                                                                                                                    |
| **Best in Genre** | **Secuencial por defecto** (prevalece seguridad). Concurrencia opt-in (CONCURRENT_FETCH=True, tipo FF) cuando se requiera mejor tiempo. Timeout HTTP; validación de status y JSON; sanitización de género; límite de páginas; manejo de campos faltantes o `null`. |
| **SQL**           | Sin `SELECT` *; JOINs y agregación explícitos; `HAVING` y orden determinista.                                                                                                                                                                                      |
| **Summarizer**    | Archivo debe existir y ser regular; límite 1 MiB; path absoluto; token solo por env; timeout HTTP; errores sin exponer detalles internos.                                                                                                                          |


### Cosas a tener en cuenta

1. **Ejercicio 2:** requiere acceso a internet y que la API de HackerRank esté disponible.
2. **Ejercicio 4:** sin `HF_TOKEN` (o `HUGGINGFACE_HUB_TOKEN`) el CLI falla con un mensaje indicando que debe configurarse la variable.
3. **SQL:** la consulta usa concatenación con `||` (compatible con PostgreSQL, SQLite, Oracle). En MySQL usar `CONCAT(first_name, ' ', last_name)` si el entorno lo exige.
4. **Tests:** se pueden añadir tests unitarios (pytest para Python, `testing` para Go) sin cambiar las firmas ni el comportamiento esperado de las soluciones.

### Cache (ejercicio 2)

El **challenge no menciona cache**. Dejar resultados en cache (p. ej. por género) mejoraría tiempos en llamadas repetidas y reduciría carga a la API, pero:

- **No lo implementamos por defecto** para no cambiar el contrato: cada llamada a `bestInGenre(genre)` hace requests reales y devuelve datos actuales. Así los tests automáticos que asumen “1 llamada = N requests” no se ven afectados.
- **Mejora futura:** cache en memoria (o con TTL) por género, opcional y desactivado por defecto, si en tu entorno quieres reducir llamadas a la API.

---

