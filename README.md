# Planify

Aplicación web de gestión de tareas con autenticación de usuarios, aislamiento multi-usuario y operaciones CRUD sobre API REST (Flask + SQLite), acompañada de pruebas automatizadas E2E con Selenium WebDriver y Pytest.

## Requisitos
- Python 3.10 o superior
- Google Chrome

## Instalación y ejecución
1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Ejecutar la aplicación:
   ```bash
   python app.py
   ```
3. Abrir `http://127.0.0.1:5000` en el navegador.

## Pruebas automatizadas (Selenium)
Para correr la suite completa (con Chrome visible por defecto, capturas por escenario y reporte HTML):
```bash
python -m pytest
```
Para ejecución rápida en modo headless:
```powershell
$env:HEADLESS="1"; python -m pytest
```
- Reporte HTML generado: `reports/report.html`
- Capturas de pantalla: `reports/screenshots/`

## Historias de Usuario (Base Sprint 1)

| Historia de Usuario | Archivo de prueba |
| --- | --- |
| HU-01: Registro de usuario | `tests/test_hu01_register.py` |
| HU-02: Inicio y cierre de sesión | `tests/test_hu02_login.py` |
| HU-04: Crear nueva tarea | `tests/test_hu04_create_task.py` |
| HU-05: Listar y filtrar tareas | `tests/test_hu05_list_filter_tasks.py` |
| HU-06: Actualizar tarea y cambiar estado | `tests/test_hu06_update_task.py` |
| HU-07: Eliminar tarea con confirmación | `tests/test_hu07_delete_task.py` |
