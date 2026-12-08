import pytest


@pytest.mark.happy_path
def test_hu05_camino_feliz_listar_y_filtrar(authenticated_tasks_page):
    """HU-05 - Camino feliz: listar tareas y filtrar por estado y prioridad."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(title="Tarea Alta Pendiente", priority="Alta")
    tasks_page.wait_for_task_count(1)

    tasks_page.create_task(title="Tarea Baja Completada", priority="Baja")
    tasks_page.wait_for_task_count(2)

    tasks_page.toggle_task_status("Tarea Baja Completada", "Completada")

    # Filtrar por prioridad Alta
    tasks_page.filter_by(status="", priority="Alta")
    tasks_page.wait_for_task_count(1)
    assert tasks_page.get_task_titles() == ["Tarea Alta Pendiente"]

    # Filtrar por estado Completada
    tasks_page.filter_by(status="Completada", priority="")
    tasks_page.wait_for_task_count(1)
    assert tasks_page.get_task_titles() == ["Tarea Baja Completada"]

    # Quitar filtros
    tasks_page.filter_by(status="", priority="")
    tasks_page.wait_for_task_count(2)


@pytest.mark.negative
def test_hu05_negativo_filtros_sin_coincidencias(authenticated_tasks_page):
    """HU-05 - Prueba negativa: combinacion de filtros sin resultados muestra estado vacio."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(title="Solo Media Pendiente", priority="Media")
    tasks_page.wait_for_task_count(1)

    tasks_page.filter_by(status="Completada", priority="Alta")
    tasks_page.wait_for_task_count(0)

    assert "No hay tareas para mostrar." in tasks_page.get_empty_state_text()


@pytest.mark.boundary
def test_hu05_limites_cero_y_multiples_tareas(authenticated_tasks_page):
    """HU-05 - Prueba de limites: estado inicial con 0 tareas y conteo con multiples tareas."""
    tasks_page = authenticated_tasks_page

    # Limite inferior: 0 tareas
    assert tasks_page.get_task_count() == 0
    assert "No hay tareas para mostrar." in tasks_page.get_empty_state_text()

    # Multiples tareas consecutivas
    for idx in range(1, 6):
        tasks_page.create_task(title=f"Tarea lote {idx}", priority="Media")
        tasks_page.wait_for_task_count(idx)

    assert tasks_page.get_task_count() == 5
    assert len(tasks_page.get_task_titles()) == 5
