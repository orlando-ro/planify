import pytest


@pytest.mark.happy_path
def test_hu09_camino_feliz_buscar_texto_y_ordenar_prioridad(authenticated_tasks_page):
    """HU-09 - Camino feliz: buscar texto en titulo/descripcion y ordenar por prioridad descendente."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(
        title="Informe mensual",
        description="Revisar presupuesto del proyecto",
        priority="Baja",
    )
    tasks_page.wait_for_task_visible("Informe mensual")

    tasks_page.create_task(
        title="Planificar presupuesto",
        description="Cerrar gastos del trimestre",
        priority="Alta",
    )
    tasks_page.wait_for_task_visible("Planificar presupuesto")

    tasks_page.create_task(
        title="Validar facturas",
        description="Control de PRESUPUESTO anual",
        priority="Media",
    )
    tasks_page.wait_for_task_visible("Validar facturas")

    tasks_page.create_task(
        title="Comprar suministros",
        description="Papeleria de oficina",
        priority="Alta",
    )
    tasks_page.wait_for_task_count(4)

    tasks_page.search_tasks("presupuesto")
    tasks_page.wait_for_task_count(3)

    tasks_page.sort_by("priority_desc")
    expected_order = [
        "Planificar presupuesto",
        "Validar facturas",
        "Informe mensual",
    ]
    tasks_page.wait.until(lambda _: tasks_page.get_task_titles() == expected_order)
    assert tasks_page.get_task_titles() == expected_order


@pytest.mark.negative
def test_hu09_negativo_busqueda_sin_coincidencias(authenticated_tasks_page):
    """HU-09 - Prueba negativa: busqueda sin coincidencias muestra contador (0) y estado vacio."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(
        title="Preparar entrega final",
        description="Revisar pruebas de regresion",
        priority="Media",
    )
    tasks_page.wait_for_task_count(1)

    tasks_page.search_tasks("texto-inexistente-hu09-999")
    tasks_page.wait_for_task_count(0)

    assert tasks_page.get_task_count() == 0
    assert tasks_page.get_task_titles() == []
    assert tasks_page.get_empty_state_text() != ""


@pytest.mark.boundary
def test_hu09_limites_ordenar_fecha_con_tareas_sin_fecha_y_limpiar(
    authenticated_tasks_page,
):
    """HU-09 - Limites: due_date_asc deja tareas sin fecha al final y limpiar busqueda restaura todas."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_task(
        title="Tarea sin fecha",
        description="Pendiente por agendar",
        priority="Alta",
        due_date="",
    )
    tasks_page.wait_for_task_visible("Tarea sin fecha")

    tasks_page.create_task(
        title="Tarea fecha lejana",
        description="Entrega de cierre",
        priority="Media",
        due_date="2028-12-20",
    )
    tasks_page.wait_for_task_visible("Tarea fecha lejana")

    tasks_page.create_task(
        title="Tarea fecha cercana",
        description="Entrega inmediata",
        priority="Baja",
        due_date="2026-06-15",
    )
    tasks_page.wait_for_task_count(3)

    tasks_page.sort_by("due_date_asc")
    expected_order = [
        "Tarea fecha cercana",
        "Tarea fecha lejana",
        "Tarea sin fecha",
    ]
    tasks_page.wait.until(lambda _: tasks_page.get_task_titles() == expected_order)
    assert tasks_page.get_task_titles() == expected_order

    tasks_page.search_tasks("lejana")
    tasks_page.wait_for_task_count(1)
    assert tasks_page.get_task_titles() == ["Tarea fecha lejana"]

    tasks_page.search_tasks("")
    tasks_page.wait_for_task_count(3)
    tasks_page.wait.until(lambda _: tasks_page.get_task_titles() == expected_order)
    assert tasks_page.get_task_titles() == expected_order
