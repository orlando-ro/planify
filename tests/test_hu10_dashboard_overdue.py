import pytest


@pytest.mark.happy_path
def test_hu10_camino_feliz_metricas_y_alerta_tarea_vencida(authenticated_tasks_page):
    """HU-10 - Camino feliz: metricas KPI, progreso 50% y alerta Vencida solo en tarea atrasada."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(
        title="Tarea atrasada",
        description="Debe mostrar badge Vencida",
        priority="Alta",
        due_date="2025-01-01",
    )
    tasks_page.wait_for_task_visible("Tarea atrasada")

    tasks_page.create_task(
        title="Tarea futura",
        description="Se marcara completada",
        priority="Media",
        due_date="2099-12-31",
    )
    tasks_page.wait_for_task_count(2)

    tasks_page.toggle_task_status("Tarea futura", "Completada")

    expected = {
        "total": 2,
        "pending": 1,
        "completed": 1,
        "overdue": 1,
        "progress": "50%",
    }
    metrics = tasks_page.wait_for_summary_metrics(expected)
    assert metrics == expected

    overdue_info = tasks_page.get_task_info("Tarea atrasada")
    completed_info = tasks_page.get_task_info("Tarea futura")
    assert overdue_info["is_overdue"] is True
    assert completed_info["is_overdue"] is False


@pytest.mark.negative
def test_hu10_negativo_completada_o_sin_fecha_no_es_vencida(authenticated_tasks_page):
    """HU-10 - Prueba negativa: tarea completada con fecha pasada y pendiente sin fecha no son vencidas."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(
        title="Tarea pasada completada",
        description="Al completarse deja de estar vencida",
        priority="Alta",
        due_date="2025-01-01",
    )
    tasks_page.wait_for_task_visible("Tarea pasada completada")

    tasks_page.create_task(
        title="Tarea sin fecha",
        description="Sin fecha limite nunca es vencida",
        priority="Baja",
        due_date="",
    )
    tasks_page.wait_for_task_count(2)

    tasks_page.toggle_task_status("Tarea pasada completada", "Completada")

    expected = {
        "total": 2,
        "pending": 1,
        "completed": 1,
        "overdue": 0,
        "progress": "50%",
    }
    metrics = tasks_page.wait_for_summary_metrics(expected)
    assert metrics == expected

    assert tasks_page.get_task_info("Tarea pasada completada")["is_overdue"] is False
    assert tasks_page.get_task_info("Tarea sin fecha")["is_overdue"] is False


@pytest.mark.boundary
def test_hu10_limites_cero_tareas_y_cien_por_ciento(authenticated_tasks_page):
    """HU-10 - Limites: 0 tareas muestra 0% y completar todas alcanza 100% con 0 vencidas."""
    tasks_page = authenticated_tasks_page

    initial_expected = {
        "total": 0,
        "pending": 0,
        "completed": 0,
        "overdue": 0,
        "progress": "0%",
    }
    assert tasks_page.wait_for_summary_metrics(initial_expected) == initial_expected

    tasks_page.create_task(
        title="Tarea limite 1",
        description="Primera tarea",
        priority="Media",
        due_date="2099-06-01",
    )
    tasks_page.wait_for_task_visible("Tarea limite 1")

    tasks_page.create_task(
        title="Tarea limite 2",
        description="Segunda tarea",
        priority="Alta",
        due_date="2099-07-01",
    )
    tasks_page.wait_for_task_count(2)

    tasks_page.toggle_task_status("Tarea limite 1", "Completada")
    tasks_page.toggle_task_status("Tarea limite 2", "Completada")

    final_expected = {
        "total": 2,
        "pending": 0,
        "completed": 2,
        "overdue": 0,
        "progress": "100%",
    }
    assert tasks_page.wait_for_summary_metrics(final_expected) == final_expected
