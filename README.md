# Planify – Sistema Web de Gestión y Seguimiento de Tareas (Release 1 — v1.0.0)

**Planify** es una aplicación web modular de gestión y seguimiento de tareas con autenticación de usuarios, aislamiento multi-usuario, gestión de perfil, categorías personalizadas, búsqueda y ordenamiento, y panel de métricas con alertas de tareas vencidas. Incluye una suite automatizada E2E de **31 pruebas** con Selenium WebDriver 4, Pytest, Page Object Model (POM) y reportes autocontenidos con `pytest-html`.

---

## Arquitectura por Componentes

El sistema está organizado en cuatro componentes desacoplados:

1. **Presentación (`templates/`, `static/`)**: Vistas HTML5 (`login.html`, `index.html`), estilos CSS3 (`static/styles.css`) y módulos Vanilla JS ES Modules (`main.js`, `profile.js`, `categories.js`, `create.js`, `list.js`, `update.js`, `delete.js`, `summary.js`).
2. **Controladores REST (`app.py`, `routes/`)**: Aplicación Flask 3.1 y Blueprints modulares para autenticación (`auth.py`), perfil (`profile.py`), categorías (`categories.py`), CRUD de tareas (`create_task.py`, `list_tasks.py`, `update_task.py`, `delete_task.py`) y métricas (`summary.py`).
3. **Persistencia (`database.py`)**: Base de datos relacional SQLite3 con tablas `users`, `categories` y `tasks`, integridad referencial habilitada (`PRAGMA foreign_keys = ON`) y `ON DELETE SET NULL` al eliminar categorías en uso.
4. **QA Automatizado (`tests/`)**: Suite E2E con patrón Page Object Model (`tests/pages/base_page.py`, `auth_page.py`, `tasks_page.py`), fixtures aisladas (`tests/conftest.py`) y 10 archivos de pruebas (`test_hu01` a `test_hu10`) marcados con `happy_path`, `negative` y `boundary`.

---

## Requisitos

- Python 3.10 o superior
- Google Chrome

## Instalación y Ejecución

1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Iniciar la aplicación:
   ```bash
   python app.py
   ```
3. Abrir en el navegador: `http://127.0.0.1:5000`

---

## Pruebas Automatizadas (31 Pruebas Selenium)

Para ejecutar la suite completa de **31 pruebas** con Chrome visible, generación de reporte HTML autocontenido y capturas automáticas por prueba:

```bash
python -m pytest
```
(o simplemente `pytest`)

Para una ejecución rápida en modo headless (sin ventana visible):

```powershell
$env:HEADLESS="1"; python -m pytest
```

**Artefactos generados:**
- Reporte HTML: `reports/report.html`
- Capturas de pantalla: `reports/screenshots/`

---

## Flujo de Trabajo — Trunk Based Development (TBD)

El repositorio sigue **Trunk Based Development** sobre una única rama principal estable y siempre en verde (`main`):

- Cada nueva historia de usuario se desarrolló en una rama efímera corta desde `main`:
  - `hu-03-perfil`
  - `hu-08-categorias`
  - `hu-09-busqueda-orden`
  - `hu-10-metricas-vencidas`
- Cada rama aplicó commits progresivos (backend/BD, frontend/UI y pruebas Selenium/POM), se validó con el 100 % de la suite en verde y se integró a `main` con `--no-ff` antes de eliminarse.
- El Primer Release queda etiquetado directamente sobre `main` con el tag **`v1.0.0`**.

---

## Trazabilidad 1:1 — Tablero Jira y 10 Historias de Usuario

**Tablero oficial en Jira:** [Proyecto PLAN — Backlog y Épicas](https://orlandoe.atlassian.net/jira/software/projects/PLAN/boards/2/backlog?epics=visible)

| Clave Jira | Historia de Usuario | Archivo de Prueba |
| --- | --- | --- |
| `PLAN-5` | `HU-01`: Registro de usuario | `tests/test_hu01_register.py` |
| `PLAN-6` | `HU-02`: Inicio y cierre de sesión | `tests/test_hu02_login.py` |
| `PLAN-7` | `HU-03`: Gestión de perfil y cambio de contraseña | `tests/test_hu03_profile_password.py` |
| `PLAN-8` | `HU-04`: Crear nueva tarea | `tests/test_hu04_create_task.py` |
| `PLAN-9` | `HU-05`: Listar y filtrar tareas por estado y prioridad | `tests/test_hu05_list_filter_tasks.py` |
| `PLAN-10` | `HU-06`: Editar tarea y cambiar estado | `tests/test_hu06_update_task.py` |
| `PLAN-11` | `HU-07`: Eliminar tarea con confirmación | `tests/test_hu07_delete_task.py` |
| `PLAN-12` | `HU-08`: Gestión de categorías personalizadas y asignación | `tests/test_hu08_categories.py` |
| `PLAN-13` | `HU-09`: Búsqueda por texto y ordenamiento de tareas | `tests/test_hu09_search_sort.py` |
| `PLAN-14` | `HU-10`: Panel de métricas y alertas de tareas vencidas | `tests/test_hu10_dashboard_overdue.py` |
