import pytest


@pytest.mark.happy_path
def test_hu08_camino_feliz_crear_asignar_y_filtrar_categoria(authenticated_tasks_page):
    """HU-08 - Camino feliz: crear categorias, asignar a tareas, verificar badge y filtrar."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_category("Estudio")
    tasks_page.wait_for_category_visible("Estudio")
    tasks_page.create_category("Trabajo")
    tasks_page.wait_for_category_visible("Trabajo")

    categories = tasks_page.get_category_names()
    assert "Estudio" in categories
    assert "Trabajo" in categories

    tasks_page.create_task(
        title="Practicar Selenium POM",
        description="Repasar selectores de categorias",
        priority="Alta",
        category="Estudio",
    )
    tasks_page.wait_for_task_visible("Practicar Selenium POM")

    tasks_page.create_task(
        title="Preparar reporte semanal",
        description="Enviar avance al equipo",
        priority="Media",
        category="Trabajo",
    )
    tasks_page.wait_for_task_count(2)

    study_info = tasks_page.get_task_info("Practicar Selenium POM")
    assert study_info["priority"] == "Alta"
    assert study_info["status"] == "Pendiente"
    assert study_info["category"] == "Estudio"

    work_info = tasks_page.get_task_info("Preparar reporte semanal")
    assert work_info["category"] == "Trabajo"

    tasks_page.filter_by(category="Estudio")
    tasks_page.wait_for_task_count(1)
    assert tasks_page.get_task_titles() == ["Practicar Selenium POM"]

    tasks_page.filter_by(category="")
    tasks_page.wait_for_task_count(2)


@pytest.mark.negative
def test_hu08_negativo_categoria_vacia_y_duplicada(authenticated_tasks_page):
    """HU-08 - Prueba negativa: nombre vacio y duplicado (exacto y case-insensitive)."""
    tasks_page = authenticated_tasks_page

    tasks_page.create_category("")
    assert (
        tasks_page.wait_for_category_feedback(
            "El nombre de la categoría es obligatorio."
        )
        == "El nombre de la categoría es obligatorio."
    )

    tasks_page.create_category("Estudio")
    tasks_page.wait_for_category_visible("Estudio")

    tasks_page.create_category("Estudio")
    assert (
        tasks_page.wait_for_category_feedback(
            "Ya existe una categoría con ese nombre."
        )
        == "Ya existe una categoría con ese nombre."
    )

    tasks_page.create_category("estudio")
    assert (
        tasks_page.wait_for_category_feedback(
            "Ya existe una categoría con ese nombre."
        )
        == "Ya existe una categoría con ese nombre."
    )

    assert tasks_page.get_category_names() == ["Estudio"]


@pytest.mark.boundary
def test_hu08_limites_longitud_y_eliminar_categoria_en_uso(authenticated_tasks_page):
    """HU-08 - Limites: rechaza 1 y 31 chars, acepta 2 y 30, y eliminar categoria en uso conserva la tarea."""
    tasks_page = authenticated_tasks_page

    # Limite inferior invalido: 1 caracter
    tasks_page.create_category("A")
    assert (
        tasks_page.wait_for_category_feedback(
            "La categoría debe tener entre 2 y 30 caracteres."
        )
        == "La categoría debe tener entre 2 y 30 caracteres."
    )

    # Limite superior invalido: 31 caracteres
    tasks_page.create_category("A" * 31)
    assert (
        tasks_page.wait_for_category_feedback(
            "La categoría debe tener entre 2 y 30 caracteres."
        )
        == "La categoría debe tener entre 2 y 30 caracteres."
    )

    # Limites validos exactos: 2 y 30 caracteres
    min_valid = "TI"
    max_valid = "CategoriaLimiteTreintaChars123"
    assert len(min_valid) == 2
    assert len(max_valid) == 30

    tasks_page.create_category(min_valid)
    tasks_page.wait_for_category_visible(min_valid)
    tasks_page.create_category(max_valid)
    tasks_page.wait_for_category_visible(max_valid)

    # Asignar categoria en uso a una tarea
    task_title = "Tarea con categoria en uso"
    tasks_page.create_task(
        title=task_title,
        description="Debe conservarse al eliminar la categoria",
        priority="Media",
        category=min_valid,
    )
    tasks_page.wait_for_task_visible(task_title)
    assert tasks_page.get_task_info(task_title)["category"] == min_valid

    # Eliminar categoria asignada y verificar que la tarea permanece sin categoria
    tasks_page.delete_category(min_valid)
    tasks_page.wait.until(lambda _: min_valid not in tasks_page.get_category_names())
    tasks_page.wait.until(lambda _: tasks_page.get_task_info(task_title)["category"] == "")

    assert tasks_page.get_task_count() == 1
    assert task_title in tasks_page.get_task_titles()
    assert tasks_page.get_task_info(task_title)["category"] == ""
