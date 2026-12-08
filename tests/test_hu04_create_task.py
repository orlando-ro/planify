import pytest


@pytest.mark.happy_path
def test_hu04_camino_feliz_crear_tarea_completa(authenticated_tasks_page):
    """HU-04 - Camino feliz: crear tarea con todos los campos y verla en la lista."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(
        title="Preparar entrega Selenium",
        description="Ejecutar pruebas automatizadas y revisar reporte HTML",
        priority="Alta",
        due_date="2026-12-15",
    )

    feedback = tasks_page.wait_for_create_feedback()
    assert "creada correctamente" in feedback
    tasks_page.wait_for_task_visible("Preparar entrega Selenium")
    tasks_page.wait_for_task_count(1)

    info = tasks_page.get_task_info("Preparar entrega Selenium")
    assert info["priority"] == "Alta"
    assert info["status"] == "Pendiente"
    assert "reporte HTML" in info["description"]
    assert "2026-12-15" in info["due_date"]


@pytest.mark.negative
def test_hu04_negativo_crear_tarea_titulo_vacio_o_espacios(authenticated_tasks_page):
    """HU-04 - Prueba negativa: rechaza titulo vacio y solo espacios."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(title="   ", description="Sin titulo valido", priority="Media")
    feedback = tasks_page.wait_for_create_feedback()

    assert "El título es obligatorio." in feedback
    assert tasks_page.get_task_count() == 0


@pytest.mark.boundary
def test_hu04_limites_longitud_titulo(authenticated_tasks_page):
    """HU-04 - Prueba de limites: acepta 1 y 100 caracteres; rechaza 101 caracteres."""
    tasks_page = authenticated_tasks_page

    # Limite minimo valido: 1 caracter
    tasks_page.create_task(title="A", priority="Baja")
    tasks_page.wait_for_task_visible("A")
    tasks_page.wait_for_task_count(1)

    # Limite maximo valido: 100 caracteres exactos
    title_100 = "T" * 100
    tasks_page.create_task(title=title_100, priority="Media")
    tasks_page.wait_for_task_visible(title_100)
    tasks_page.wait_for_task_count(2)

    # Excede el limite maximo: 101 caracteres
    title_101 = "X" * 101
    tasks_page.create_task(title=title_101, priority="Alta")
    feedback = tasks_page.wait_for_create_feedback()

    assert "no puede superar los 100 caracteres" in feedback
    assert tasks_page.get_task_count() == 2
