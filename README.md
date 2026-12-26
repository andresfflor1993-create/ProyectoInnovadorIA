# P18 · Motor Normativo Pensional

Prototipo funcional del **Motor Normativo Pensional** (Proyecto 18 · GFT Colombia / Porvenir), basado en la especificación `P18 Documento v0.2` ([`docs/P18_SPEC.md`](docs/P18_SPEC.md)).

> **Aviso importante:** Este repositorio contiene una **demostración con datos sintéticos**. Las reglas y parámetros se derivan del documento de trabajo **P18 v0.2** (Ley 2381 de 2024, Ley 100 de 1993 y seguimiento de la Sentencia C-264 de 2026 al 22 de diciembre de 2026) y **requieren validación jurídica y actuarial formal** antes de cualquier uso productivo. Esta herramienta entrega información general y **no constituye asesoría pensional**.

## Principio de diseño

> **La IA lee y propone. Una abogada y un actuario aprueban. Un motor sin IA calcula.**

Todos los cálculos de régimen, transición, distribución de aportes (Colpensiones vs ACCAI) y trazabilidad se ejecutan de forma **100 % determinística** con aritmética decimal exacta (`Decimal` / `ROUND_HALF_UP`) y huella criptográfica SHA-256, sin llamadas a modelos de lenguaje.

## Arquitectura y estructura del repositorio

```text
ProyectoInnovadorIA/
├── docs/
│   └── P18_SPEC.md                 # Especificación base P18 v0.2
├── spec/
│   ├── schema.json                 # Esquema JSON Schema (Draft 2020-12) para reglas
│   ├── rules_v1.json               # 37 reglas (28 base + 9 devueltas) — corte 2027-04-01, umbral 2,3 SMMLV
│   ├── rules_v2_sim.json           # 37 reglas (simulación) — corte 2028-04-01, umbral 3,0 SMMLV, Art. 36
│   ├── dispositions.json           # Las 9 disposiciones devueltas a la Cámara (C-264 de 2026)
│   ├── generate_synthetic.py       # Generador determinístico (semilla 2381, stdlib)
│   ├── affiliates_synthetic.json   # 250 afiliados sintéticos
│   └── golden_cases.json           # 40 casos dorados (incluye caso ficticio de Rosa, Sec. 5)
├── engine/
│   ├── models.py                   # Modelos de datos (dataclasses)
│   ├── rules_engine.py             # Motor determinístico con traza paso a paso y hash SHA-256
│   ├── versioning.py               # Versionado, flujo maker-checker y bitácora encadenada
│   ├── simulator.py                # Simulador de impacto por lotes (v1 vs v2 / overrides)
│   ├── server.py                   # Servidor HTTP/JSON REST API + estáticos (stdlib)
│   └── audit_log.json              # Bitácora persistida de versiones y transiciones
├── web/
│   ├── index.html                  # Interfaz web en español de Colombia (sin build step)
│   ├── styles.css                  # Diseño ejecutivo y accesible (WCAG 2.2 AA)
│   └── app.js                      # Lógica de 4 vistas conectada a la API REST
└── tests/
    └── test_p18.py                 # Suite automatizada unittest (17 pruebas)
```

## Requisitos

- **Python 3.12+** (solo biblioteca estándar; no requiere `pip install`).
- **Node.js** (opcional, únicamente para validar la sintaxis de `web/app.js` con `node --check`).

## Cómo ejecutar la aplicación

```bash
python3 engine/server.py
```

Por defecto escucha en `http://0.0.0.0:8080` (configurable con la variable de entorno `PORT`).

```bash
PORT=9090 python3 engine/server.py
```

### Vistas incluidas en la interfaz web (`web/`)

1. **Simulador de Afiliado:** casos dorados precargados (incluido Rosa, Sección 5), evaluación individual con distribución visual Colpensiones vs ACCAI, alerta de disposiciones devueltas y traza paso a paso con cita legal y huella SHA-256.
2. **Impacto Normativo:** comparación `v1` vs `v2` (o ajuste personalizado de `umbral_smmlv`) sobre los 250 afiliados sintéticos, KPIs de impacto, gráfico SVG de transiciones de régimen y tabla filtrable de diferencias.
3. **Catálogo de Reglas y 9 Devueltas:** tabla filtrable de las 37 reglas y panel dedicado para las 9 disposiciones devueltas (Sentencia C-264 de 2026).
4. **Versiones y Auditoría (Maker-Checker):** huellas SHA-256, flujo `submit` / `approve` / `reject` con segregación de funciones (`maker != checker` y roles autorizados `juridica`, `actuaria`, `direccion`) y línea de tiempo de auditoría.

### Endpoints principales de la API REST

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Estado del motor y conteos base |
| `GET` | `/api/rules?version=v1\|v2` | Catálogo completo de reglas, parámetros y disposiciones |
| `GET` | `/api/dispositions` | Las 9 disposiciones devueltas |
| `GET` | `/api/affiliates?limit=50&offset=0&regime=...` | Cohorte sintética paginada |
| `GET` | `/api/golden-cases` | Los 40 casos dorados de referencia |
| `POST` | `/api/evaluate` | Evalúa un afiliado y devuelve traza completa + hash SHA-256 |
| `POST` | `/api/simulate` | Simula impacto entre dos versiones u overrides |
| `GET` | `/api/versions` | Versiones de reglas, estado y huella SHA-256 |
| `POST` | `/api/versions/transition` | Transición maker-checker (`submit`, `approve`, `reject`) |
| `GET` | `/api/audit` | Bitácora cronológica de auditoría |

## Cómo ejecutar las pruebas

```bash
# Suite completa (esquemas, determinismo, 40 casos dorados, maker-checker,
# simulador de impacto, API HTTP en vivo, activos estáticos y sintaxis JS)
python3 -m unittest discover -s tests -v

# Verificación individual de sintaxis JavaScript
node --check web/app.js
```

Para regenerar los datos sintéticos de forma determinística (semilla fija `2381`):

```bash
python3 spec/generate_synthetic.py
```

## Resultados de verificación actuales

- `python3 -m unittest discover -s tests -v`: **17/17 pruebas aprobadas**
- Casos dorados (`spec/golden_cases.json`): **40/40 aprobados**
- Reglas estructuradas: **37** (`v1` y `v2`), **9** disposiciones devueltas
- Cohorte sintética: **250** afiliados (`v1` vs `v2`: **124** afectados, **47** cambios de régimen)
- `node --check web/app.js`: **OK** (sin errores de sintaxis)
