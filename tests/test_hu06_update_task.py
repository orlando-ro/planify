import pytest


@pytest.mark.happy_path
def test_hu06_camino_feliz_editar_modal_y_toggle_estado(authenticated_tasks_page):
    """HU-06 - Camino feliz: editar campos desde modal y alternar estado Completar/Reabrir."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(
        title="Tarea original",
        description="Descripcion inicial",
        priority="Baja",
        due_date="2026-12-10",
    )
    tasks_page.wait_for_task_visible("Tarea original")

    tasks_page.open_edit_modal("Tarea original")
    tasks_page.submit_edit_modal(
        title="Tarea actualizada",
        description="Descripcion editada correctamente",
        priority="Alta",
        status="Completada",
        due_date="2026-12-20",
    )
    tasks_page.wait_edit_modal_closed()
    tasks_page.wait_for_task_visible("Tarea actualizada")

    info = tasks_page.get_task_info("Tarea actualizada")
    assert info["priority"] == "Alta"
    assert info["status"] == "Completada"
    assert "Descripcion editada correctamente" in info["description"]
    assert "2026-12-20" in info["due_date"]

    # Alternar rapidamente de Completada -> Pendiente -> Completada
    tasks_page.toggle_task_status("Tarea actualizada", "Pendiente")
    assert tasks_page.get_task_info("Tarea actualizada")["status"] == "Pendiente"

    tasks_page.toggle_task_status("Tarea actualizada", "Completada")
    assert tasks_page.get_task_info("Tarea actualizada")["status"] == "Completada"


@pytest.mark.negative
def test_hu06_negativo_editar_titulo_vacio(authenticated_tasks_page):
    """HU-06 - Prueba negativa: guardar edicion con titulo vacio muestra error y conserva datos."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(title="Tarea protegida", priority="Media")
    tasks_page.wait_for_task_visible("Tarea protegida")

    tasks_page.open_edit_modal("Tarea protegida")
    tasks_page.submit_edit_modal(title="   ")

    feedback = tasks_page.wait_for_edit_feedback()
    assert "El título es obligatorio." in feedback

    tasks_page.close_edit_modal()
    assert "Tarea protegida" in tasks_page.get_task_titles()


@pytest.mark.boundary
def test_hu06_limites_editar_longitud_titulo(authenticated_tasks_page):
    """HU-06 - Prueba de limites: acepta editar a 1 y 100 caracteres; rechaza 101 caracteres."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(title="Base limite", priority="Media")
    tasks_page.wait_for_task_visible("Base limite")

    # Limite minimo valido: 1 caracter
    tasks_page.open_edit_modal("Base limite")
    tasks_page.submit_edit_modal(title="Z")
    tasks_page.wait_edit_modal_closed()
    tasks_page.wait_for_task_visible("Z")

    # Limite maximo valido: 100 caracteres
    title_100 = "E" * 100
    tasks_page.open_edit_modal("Z")
    tasks_page.submit_edit_modal(title=title_100)
    tasks_page.wait_edit_modal_closed()
    tasks_page.wait_for_task_visible(title_100)

    # Excede el maximo: 101 caracteres rechazado
    tasks_page.open_edit_modal(title_100)
    tasks_page.submit_edit_modal(title="Y" * 101)
    feedback = tasks_page.wait_for_edit_feedback()

    assert "no puede superar los 100 caracteres" in feedback
