import uuid

import pytest

from tests.pages.auth_page import AuthPage


@pytest.mark.happy_path
def test_hu01_camino_feliz_registro_exitoso(driver, live_server, unique_credentials):
    """HU-01 - Camino feliz: registrar cuenta valida redirige a /login."""
    username, password = unique_credentials
    auth_page = AuthPage(driver, live_server)

    auth_page.open_register()
    auth_page.register(username, password)

    assert auth_page.wait_until_on_login()
    assert auth_page.is_on_login()


@pytest.mark.negative
def test_hu01_negativo_usuario_duplicado(driver, live_server, unique_credentials):
    """HU-01 - Prueba negativa: registrar usuario ya existente muestra error."""
    username, password = unique_credentials
    auth_page = AuthPage(driver, live_server)

    auth_page.open_register()
    auth_page.register(username, password)
    assert auth_page.wait_until_on_login()

    auth_page.open_register()
    auth_page.register(username, password)

    assert auth_page.is_on_register()
    assert "ya está registrado" in auth_page.get_error_message()


@pytest.mark.negative
def test_hu01_negativo_campos_vacios(driver, live_server):
    """HU-01 - Prueba negativa: enviar registro con campos vacios muestra error."""
    auth_page = AuthPage(driver, live_server)

    auth_page.open_register()
    auth_page.register("", "")

    assert auth_page.is_on_register()
    assert "Debes completar usuario y contraseña." in auth_page.get_error_message()


@pytest.mark.boundary
def test_hu01_limites_longitud_usuario_y_contrasena(driver, live_server):
    """HU-01 - Prueba de limites: rechaza <3 chars y >50 chars; acepta limite minimo (3 chars)."""
    auth_page = AuthPage(driver, live_server)

    # Por debajo del minimo (2 caracteres)
    auth_page.open_register()
    auth_page.register("ab", "1234")
    assert "entre 3 y 50 caracteres" in auth_page.get_error_message()

    # Por encima del maximo (51 caracteres)
    auth_page.open_register()
    auth_page.register("u" * 51, "1234")
    assert "entre 3 y 50 caracteres" in auth_page.get_error_message()

    # Contrasena por debajo del minimo (3 caracteres)
    auth_page.open_register()
    auth_page.register(f"usr_{uuid.uuid4().hex[:6]}", "123")
    assert "entre 4 y 100 caracteres" in auth_page.get_error_message()

    # Limite minimo valido exacto (usuario de 3 caracteres y contrasena de 4 caracteres)
    min_user = f"u{uuid.uuid4().hex[:2]}"
    auth_page.open_register()
    auth_page.register(min_user, "1234")
    assert auth_page.wait_until_on_login()
