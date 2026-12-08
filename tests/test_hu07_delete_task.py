import pytest


@pytest.mark.happy_path
def test_hu07_camino_feliz_eliminar_confirmando(authenticated_tasks_page):
    """HU-07 - Camino feliz: confirmar eliminacion borra la tarea y actualiza contador."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(title="Tarea que permanece", priority="Baja")
    tasks_page.wait_for_task_count(1)
    tasks_page.create_task(title="Tarea a eliminar", priority="Alta")
    tasks_page.wait_for_task_count(2)

    tasks_page.delete_task("Tarea a eliminar", confirm=True)
    tasks_page.wait_for_task_count(1)

    titles = tasks_page.get_task_titles()
    assert "Tarea a eliminar" not in titles
    assert "Tarea que permanece" in titles


@pytest.mark.negative
def test_hu07_negativo_cancelar_eliminacion(authenticated_tasks_page):
    """HU-07 - Prueba negativa: cancelar confirmacion mantiene la tarea intacta."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(title="Tarea no eliminada", priority="Media")
    tasks_page.wait_for_task_count(1)

    tasks_page.delete_task("Tarea no eliminada", confirm=False)

    assert tasks_page.get_task_count() == 1
    assert "Tarea no eliminada" in tasks_page.get_task_titles()


@pytest.mark.boundary
def test_hu07_limites_eliminar_ultima_tarea(authenticated_tasks_page):
    """HU-07 - Prueba de limites: eliminar la unica tarea restante devuelve contador a (0)."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(title="Ultima tarea", priority="Alta")
    tasks_page.wait_for_task_count(1)

    tasks_page.delete_task("Ultima tarea", confirm=True)
    tasks_page.wait_for_task_count(0)

    assert "No hay tareas para mostrar." in tasks_page.get_empty_state_text()
