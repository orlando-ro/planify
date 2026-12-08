import pytest

from tests.pages.auth_page import AuthPage


@pytest.mark.happy_path
def test_hu03_camino_feliz_cambiar_contrasena_y_relogin(
    driver, live_server, unique_credentials, authenticated_tasks_page
):
    """HU-03 - Camino feliz: cambiar contrasena desde perfil y validar relogin con la nueva."""
    username, old_password = unique_credentials
    new_password = f"New_{old_password}"
    tasks_page = authenticated_tasks_page

    tasks_page.open_profile_modal()
    assert tasks_page.get_profile_username() == username

    tasks_page.change_password(old_password, new_password, new_password)
    feedback = tasks_page.wait_for_profile_feedback(
        "Contraseña actualizada correctamente."
    )
    assert feedback == "Contraseña actualizada correctamente."

    tasks_page.close_profile_modal()
    tasks_page.logout()

    auth_page = AuthPage(driver, live_server)
    assert auth_page.is_on_login()

    # La contrasena anterior ya no debe permitir iniciar sesion
    auth_page.login(username, old_password)
    assert auth_page.is_on_login()
    assert "Usuario o contraseña incorrectos." in auth_page.get_error_message()

    # La contrasena nueva debe iniciar sesion correctamente
    auth_page.login(username, new_password)
    assert tasks_page.is_loaded()
    assert tasks_page.get_username_badge() == username


@pytest.mark.negative
def test_hu03_negativo_contrasena_actual_incorrecta_y_no_coincide(
    unique_credentials, authenticated_tasks_page
):
    """HU-03 - Prueba negativa: campos vacios, actual incorrecta, no coincide e igual a actual."""
    _, current_password = unique_credentials
    tasks_page = authenticated_tasks_page

    tasks_page.open_profile_modal()

    tasks_page.change_password("", "", "")
    assert (
        tasks_page.wait_for_profile_feedback("Debes completar todos los campos.")
        == "Debes completar todos los campos."
    )

    tasks_page.change_password("WrongPass_999!", "NuevaClave123!", "NuevaClave123!")
    assert (
        tasks_page.wait_for_profile_feedback("La contraseña actual es incorrecta.")
        == "La contraseña actual es incorrecta."
    )

    tasks_page.change_password(current_password, "NuevaClave123!", "OtraClave456!")
    assert (
        tasks_page.wait_for_profile_feedback("Las contraseñas nuevas no coinciden.")
        == "Las contraseñas nuevas no coinciden."
    )

    tasks_page.change_password(current_password, current_password, current_password)
    assert (
        tasks_page.wait_for_profile_feedback(
            "La nueva contraseña debe ser diferente a la actual."
        )
        == "La nueva contraseña debe ser diferente a la actual."
    )


@pytest.mark.boundary
def test_hu03_limites_longitud_nueva_contrasena(
    unique_credentials, authenticated_tasks_page
):
    """HU-03 - Prueba de limites: rechaza 3 caracteres y acepta 4 caracteres exactos."""
    _, current_password = unique_credentials
    tasks_page = authenticated_tasks_page

    tasks_page.open_profile_modal()

    # Limite inferior invalido: 3 caracteres
    tasks_page.change_password(current_password, "123", "123")
    assert (
        tasks_page.wait_for_profile_feedback(
            "La nueva contraseña debe tener entre 4 y 100 caracteres."
        )
        == "La nueva contraseña debe tener entre 4 y 100 caracteres."
    )

    # Limite inferior valido exacto: 4 caracteres
    tasks_page.change_password(current_password, "1234", "1234")
    assert (
        tasks_page.wait_for_profile_feedback("Contraseña actualizada correctamente.")
        == "Contraseña actualizada correctamente."
    )
