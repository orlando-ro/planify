import base64
import os
import re
import shutil
import socket
import tempfile
import threading
import uuid
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from werkzeug.serving import make_server

from tests.pages.auth_page import AuthPage
from tests.pages.tasks_page import TasksPage

ROOT_DIR = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = ROOT_DIR / "reports" / "screenshots"


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def pytest_html_report_title(report):
    report.title = "Reporte de Pruebas Automatizadas Selenium - Planify"


@pytest.fixture(scope="session")
def live_server():
    """Levanta la app Flask en un puerto libre usando una BD SQLite temporal aislada."""
    temp_dir = tempfile.mkdtemp(prefix="planify_test_")
    db_path = os.path.join(temp_dir, "test_tasks.db")
    os.environ["DATABASE_PATH"] = db_path

    # Importar despues de configurar DATABASE_PATH para inicializar la BD temporal
    from app import app
    from database import init_db

    init_db()
    app.config["TESTING"] = True

    port = _find_free_port()
    server = make_server("127.0.0.1", port, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{port}"

    server.shutdown()
    thread.join(timeout=5)
    os.environ.pop("DATABASE_PATH", None)
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture(scope="session")
def browser():
    """Abre Google Chrome (visible por defecto para grabacion) y lo cierra al final."""
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    options = Options()
    options.add_argument("--window-size=1280,900")
    options.add_argument("--disable-notifications")
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )
    if os.environ.get("HEADLESS") == "1":
        options.add_argument("--headless=new")

    chrome_driver = webdriver.Chrome(options=options)
    chrome_driver.implicitly_wait(0)
    yield chrome_driver
    chrome_driver.quit()


@pytest.fixture()
def driver(browser, live_server):
    """Limpia sesion y cookies antes de cada escenario para garantizar aislamiento."""
    browser.get(f"{live_server}/login")
    browser.delete_all_cookies()
    return browser


@pytest.fixture()
def unique_credentials():
    """Genera un usuario unico por prueba para evitar colisiones."""
    suffix = uuid.uuid4().hex[:8]
    return f"usr_{suffix}", f"Pass_{suffix}!"


@pytest.fixture()
def authenticated_tasks_page(driver, live_server, unique_credentials):
    """Registra e inicia sesion con un usuario limpio y devuelve TasksPage lista."""
    username, password = unique_credentials
    auth_page = AuthPage(driver, live_server)
    auth_page.open_register()
    auth_page.register(username, password)
    auth_page.login(username, password)

    tasks_page = TasksPage(driver, live_server)
    assert tasks_page.is_loaded()
    return tasks_page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Captura pantalla automaticamente al finalizar cada prueba e incrusta en el HTML."""
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    web_driver = item.funcargs.get("driver") or item.funcargs.get("browser")
    if web_driver is None:
        return

    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", item.name)
    screenshot_path = SCREENSHOTS_DIR / f"{safe_name}.png"

    try:
        png_bytes = web_driver.get_screenshot_as_png()
        screenshot_path.write_bytes(png_bytes)

        pytest_html = item.config.pluginmanager.getplugin("html")
        if pytest_html is not None:
            encoded = base64.b64encode(png_bytes).decode("utf-8")
            extras = getattr(report, "extras", [])
            extras.append(pytest_html.extras.png(encoded, name=f"Captura: {item.name}"))
            report.extras = extras
    except Exception:
        # Si una alerta o ventana impide la captura, no abortar el reporte
        pass
