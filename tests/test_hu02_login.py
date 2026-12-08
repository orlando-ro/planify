import uuid

import pytest

from tests.pages.auth_page import AuthPage
from tests.pages.tasks_page import TasksPage


@pytest.mark.happy_path
def test_hu02_camino_feliz_login_y_logout(driver, live_server, unique_credentials):
    """HU-02 - Camino feliz: login valido accede al panel y logout cierra sesion."""
    username, password = unique_credentials
    auth_page = AuthPage(driver, live_server)

    auth_page.open_register()
    auth_page.register(username, password)
    assert auth_page.wait_until_on_login()

    auth_page.login(username, password)
    tasks_page = TasksPage(driver, live_server)
    assert tasks_page.is_loaded()
    assert tasks_page.get_username_badge() == username

    tasks_page.logout()
    assert auth_page.is_on_login()

    # Verificar que la ruta protegida "/" redirige a /login tras cerrar sesion
    driver.get(f"{live_server}/")
    assert auth_page.wait_until_on_login()


@pytest.mark.negative
def test_hu02_negativo_credenciales_incorrectas(driver, live_server, unique_credentials):
    """HU-02 - Prueba negativa: contrasena incorrecta muestra mensaje de error."""
    username, password = unique_credentials
    auth_page = AuthPage(driver, live_server)

    auth_page.open_register()
    auth_page.register(username, password)
    assert auth_page.wait_until_on_login()

    auth_page.login(username, "contrasena_incorrecta")

    assert auth_page.is_on_login()
    assert "Usuario o contraseña incorrectos." in auth_page.get_error_message()


@pytest.mark.boundary
def test_hu02_limites_espacios_y_usuario_maximo(driver, live_server):
    """HU-02 - Prueba de limites: rechaza solo espacios y acepta usuario de 50 caracteres."""
    auth_page = AuthPage(driver, live_server)

    # Limite invalido: solo espacios en blanco
    auth_page.open_login()
    auth_page.login("     ", "     ")
    assert auth_page.is_on_login()
    assert "Usuario o contraseña incorrectos." in auth_page.get_error_message()

    # Limite maximo valido: usuario exacto de 50 caracteres
    max_user = f"usr_{uuid.uuid4().hex[:6]}_" + ("x" * 39)
    assert len(max_user) == 50

    auth_page.open_register()
    auth_page.register(max_user, "Pass1234")
    assert auth_page.wait_until_on_login()

    auth_page.login(max_user, "Pass1234")
    tasks_page = TasksPage(driver, live_server)
    assert tasks_page.is_loaded()
    assert tasks_page.get_username_badge() == max_user
