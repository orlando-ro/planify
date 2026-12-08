from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from tests.pages.base_page import BasePage


class TasksPage(BasePage):
    USER_BADGE = (By.CSS_SELECTOR, ".user-badge")
    LOGOUT_LINK = (By.CSS_SELECTOR, "a[href='/logout']")

    # Panel de metricas (HU-10)
    SUMMARY_PANEL = (By.ID, "summary-panel")
    METRIC_TOTAL = (By.ID, "metric-total")
    METRIC_PENDING = (By.ID, "metric-pending")
    METRIC_COMPLETED = (By.ID, "metric-completed")
    METRIC_OVERDUE = (By.ID, "metric-overdue")
    METRIC_PROGRESS = (By.ID, "metric-progress")
    METRIC_PROGRESS_BAR = (By.ID, "metric-progress-bar")

    # Formulario de creacion
    CREATE_TITLE = (By.ID, "task-title")
    CREATE_DESCRIPTION = (By.ID, "task-description")
    CREATE_PRIORITY = (By.ID, "task-priority")
    CREATE_CATEGORY = (By.ID, "task-category")
    CREATE_DUE_DATE = (By.ID, "task-due-date")
    CREATE_SUBMIT = (By.CSS_SELECTOR, "#create-task-form button[type='submit']")
    CREATE_FEEDBACK = (By.ID, "create-feedback")

    # Categorias
    CATEGORIES_SECTION = (By.ID, "categories-section")
    CATEGORY_FORM = (By.ID, "category-form")
    CATEGORY_NAME = (By.ID, "category-name")
    CATEGORY_SUBMIT = (By.CSS_SELECTOR, "#category-form button[type='submit']")
    CATEGORY_FEEDBACK = (By.ID, "category-feedback")
    CATEGORY_LIST = (By.ID, "category-list")
    CATEGORY_CHIPS = (By.CSS_SELECTOR, "#category-list .category-chip")

    # Lista y filtros
    TASK_COUNT = (By.ID, "task-count")
    TASK_LIST = (By.ID, "task-list")
    TASK_ITEMS = (By.CSS_SELECTOR, "#task-list .task-item")
    EMPTY_STATE = (By.CSS_SELECTOR, "#task-list .empty-state")
    FILTER_STATUS = (By.ID, "filter-status")
    FILTER_PRIORITY = (By.ID, "filter-priority")
    FILTER_CATEGORY = (By.ID, "filter-category")
    SEARCH_TASKS = (By.ID, "search-tasks")
    SORT_TASKS = (By.ID, "sort-tasks")

    # Modal de edicion
    EDIT_MODAL = (By.ID, "edit-modal")
    EDIT_TITLE = (By.ID, "edit-title")
    EDIT_DESCRIPTION = (By.ID, "edit-description")
    EDIT_PRIORITY = (By.ID, "edit-priority")
    EDIT_CATEGORY = (By.ID, "edit-category")
    EDIT_STATUS = (By.ID, "edit-status")
    EDIT_DUE_DATE = (By.ID, "edit-due-date")
    EDIT_SUBMIT = (By.CSS_SELECTOR, "#edit-task-form button[type='submit']")
    EDIT_CANCEL = (By.ID, "cancel-edit-btn")
    EDIT_FEEDBACK = (By.ID, "edit-feedback")

    # Modal de perfil y cambio de contrasena
    OPEN_PROFILE_BTN = (By.ID, "open-profile-btn")
    PROFILE_MODAL = (By.ID, "profile-modal")
    CLOSE_PROFILE_MODAL = (By.ID, "close-profile-modal")
    CANCEL_PROFILE_BTN = (By.ID, "cancel-profile-btn")
    PROFILE_USERNAME = (By.ID, "profile-username")
    PROFILE_PASSWORD_FORM = (By.ID, "profile-password-form")
    CURRENT_PASSWORD = (By.ID, "current-password")
    NEW_PASSWORD = (By.ID, "new-password")
    CONFIRM_PASSWORD = (By.ID, "confirm-password")
    PROFILE_SUBMIT = (By.CSS_SELECTOR, "#profile-password-form button[type='submit']")
    PROFILE_FEEDBACK = (By.ID, "profile-feedback")

    def is_loaded(self) -> bool:
        self.find_visible(self.CREATE_TITLE)
        self.wait.until(
            lambda d: "Cargando tareas..." not in d.find_element(*self.TASK_LIST).text
        )
        return True

    def get_username_badge(self) -> str:
        return self.find_visible(self.USER_BADGE).text.strip()

    def logout(self):
        self.click(self.LOGOUT_LINK)
        self.wait.until(EC.url_contains("/login"))

    def _select_by_visible_text(self, locator, text: str):
        def _option_present(d):
            el = d.find_element(*locator)
            if not el.is_displayed():
                return False
            return any(opt.text.strip() == text for opt in Select(el).options)

        self.wait.until(_option_present)
        element = self.find_visible(locator)
        Select(element).select_by_visible_text(text)
        return element

    def create_category(self, name: str):
        self.type_text(self.CATEGORY_NAME, name)
        self.click(self.CATEGORY_SUBMIT)

    def get_category_names(self) -> list[str]:
        return self.driver.execute_script(
            """
            return Array.from(document.querySelectorAll('#category-list .category-chip')).map(chip => {
                const clone = chip.cloneNode(true);
                clone.querySelectorAll('.btn-delete-category, button').forEach(btn => btn.remove());
                return clone.textContent.trim();
            });
            """
        )

    def wait_for_category_visible(self, name: str):
        self.wait.until(lambda _: name in self.get_category_names())

    def delete_category(self, name: str):
        chips = self.driver.find_elements(*self.CATEGORY_CHIPS)
        for chip in chips:
            chip_name = self.driver.execute_script(
                """
                const clone = arguments[0].cloneNode(true);
                clone.querySelectorAll('.btn-delete-category, button').forEach(btn => btn.remove());
                return clone.textContent.trim();
                """,
                chip,
            )
            if chip_name == name:
                chip.find_element(By.CSS_SELECTOR, ".btn-delete-category").click()
                return
        raise AssertionError(f"No se encontro la categoria con nombre: {name!r}")

    def wait_for_category_feedback(
        self, expected_substring: str | None = None
    ) -> str:
        def _feedback_ready(d):
            el = d.find_element(*self.CATEGORY_FEEDBACK)
            classes = (el.get_attribute("class") or "").split()
            if "hidden" in classes or not el.is_displayed():
                return False
            text = el.text.strip()
            if not text:
                return False
            if expected_substring is not None:
                return expected_substring in text
            return True

        self.wait.until(_feedback_ready)
        return self.driver.find_element(*self.CATEGORY_FEEDBACK).text.strip()

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: str = "Media",
        due_date: str = "",
        category: str | None = None,
    ):
        self.type_text(self.CREATE_TITLE, title)
        self.type_text(self.CREATE_DESCRIPTION, description)
        self.select_by_value(self.CREATE_PRIORITY, priority)
        if category is not None:
            if category == "":
                self.select_by_value(self.CREATE_CATEGORY, "")
            else:
                self._select_by_visible_text(self.CREATE_CATEGORY, category)
        if due_date:
            date_input = self.find_visible(self.CREATE_DUE_DATE)
            self.driver.execute_script(
                "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
                date_input,
                due_date,
            )
        self.click(self.CREATE_SUBMIT)

    def wait_for_create_feedback(self) -> str:
        self.wait.until(
            lambda d: "hidden"
            not in d.find_element(*self.CREATE_FEEDBACK).get_attribute("class")
        )
        return self.driver.find_element(*self.CREATE_FEEDBACK).text.strip()

    def get_task_count(self) -> int:
        raw = self.find_visible(self.TASK_COUNT).text.strip()
        return int(raw.strip("()"))

    def wait_for_task_count(self, expected: int):
        self.wait.until(lambda _: self.get_task_count() == expected)

    def get_task_titles(self) -> list[str]:
        return self.driver.execute_script(
            "return Array.from(document.querySelectorAll('#task-list .task-item h3'))"
            ".map(el => el.textContent.trim());"
        )

    def wait_for_task_visible(self, title: str):
        self.wait.until(lambda _: title in self.get_task_titles())

    def get_empty_state_text(self) -> str:
        return self.find_visible(self.EMPTY_STATE).text.strip()

    def filter_by(
        self,
        status: str = "",
        priority: str = "",
        category: str | None = None,
    ):
        self.select_by_value(self.FILTER_STATUS, status)
        self.select_by_value(self.FILTER_PRIORITY, priority)
        if category is not None:
            if category == "":
                self.select_by_value(self.FILTER_CATEGORY, "")
            else:
                self._select_by_visible_text(self.FILTER_CATEGORY, category)
        self.wait.until(
            lambda d: "Cargando tareas..." not in d.find_element(*self.TASK_LIST).text
        )

    def search_tasks(self, query: str):
        search_input = self.find_visible(self.SEARCH_TASKS)
        search_input.clear()
        if query:
            search_input.send_keys(query)
        else:
            self.driver.execute_script(
                "arguments[0].value = ''; arguments[0].dispatchEvent(new Event('input', { bubbles: true }));",
                search_input,
            )
        self.wait.until(
            lambda d: "Cargando tareas..." not in d.find_element(*self.TASK_LIST).text
        )

    def sort_by(self, sort_value: str):
        self.select_by_value(self.SORT_TASKS, sort_value)
        self.wait.until(
            lambda d: "Cargando tareas..." not in d.find_element(*self.TASK_LIST).text
        )

    def _find_task_card(self, title: str):
        for item in self.driver.find_elements(*self.TASK_ITEMS):
            if item.find_element(By.TAG_NAME, "h3").text.strip() == title:
                return item
        raise AssertionError(f"No se encontro la tarea con titulo: {title!r}")

    def get_summary_metrics(self) -> dict:
        return {
            "total": int(self.find_visible(self.METRIC_TOTAL).text.strip()),
            "pending": int(self.find_visible(self.METRIC_PENDING).text.strip()),
            "completed": int(self.find_visible(self.METRIC_COMPLETED).text.strip()),
            "overdue": int(self.find_visible(self.METRIC_OVERDUE).text.strip()),
            "progress": self.find_visible(self.METRIC_PROGRESS).text.strip(),
        }

    def wait_for_summary_metrics(self, expected: dict) -> dict:
        def _matches(_):
            current = self.get_summary_metrics()
            return all(current.get(key) == val for key, val in expected.items())

        self.wait.until(_matches)
        return self.get_summary_metrics()

    def get_task_info(self, title: str) -> dict:
        card = self._find_task_card(title)
        badges = card.find_elements(By.CSS_SELECTOR, ".badge")
        category_els = card.find_elements(By.CSS_SELECTOR, ".badge-category")
        overdue_els = card.find_elements(By.CSS_SELECTOR, ".badge-overdue")
        desc_els = card.find_elements(By.CSS_SELECTOR, ".task-desc")
        date_els = card.find_elements(By.CSS_SELECTOR, ".task-date")
        return {
            "title": card.find_element(By.TAG_NAME, "h3").text.strip(),
            "priority": badges[0].text.strip() if len(badges) > 0 else "",
            "status": badges[1].text.strip() if len(badges) > 1 else "",
            "category": category_els[0].text.strip() if category_els else "",
            "is_overdue": any(el.text.strip() == "Vencida" for el in overdue_els),
            "description": desc_els[0].text.strip() if desc_els else "",
            "due_date": date_els[0].text.strip() if date_els else "",
        }

    def click_task_action(self, title: str, button_text: str):
        card = self._find_task_card(title)
        for btn in card.find_elements(By.CSS_SELECTOR, ".task-actions button"):
            if btn.text.strip() == button_text:
                btn.click()
                return
        raise AssertionError(f"No se encontro el boton {button_text!r} en la tarea {title!r}")

    def toggle_task_status(self, title: str, expected_status: str):
        button_label = "Completar" if expected_status == "Completada" else "Reabrir"
        self.click_task_action(title, button_label)
        self.wait.until(lambda _: self.get_task_info(title)["status"] == expected_status)

    def open_edit_modal(self, title: str):
        self.click_task_action(title, "Editar")
        self.wait.until(
            lambda d: "hidden"
            not in d.find_element(*self.EDIT_MODAL).get_attribute("class")
        )

    def submit_edit_modal(
        self,
        title: str | None = None,
        description: str | None = None,
        priority: str | None = None,
        status: str | None = None,
        due_date: str | None = None,
        category: str | None = None,
    ):
        if title is not None:
            self.type_text(self.EDIT_TITLE, title)
        if description is not None:
            self.type_text(self.EDIT_DESCRIPTION, description)
        if priority is not None:
            self.select_by_value(self.EDIT_PRIORITY, priority)
        if category is not None:
            if category == "":
                self.select_by_value(self.EDIT_CATEGORY, "")
            else:
                self._select_by_visible_text(self.EDIT_CATEGORY, category)
        if status is not None:
            self.select_by_value(self.EDIT_STATUS, status)
        if due_date is not None:
            date_input = self.find_visible(self.EDIT_DUE_DATE)
            self.driver.execute_script(
                "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
                date_input,
                due_date,
            )
        self.click(self.EDIT_SUBMIT)

    def wait_edit_modal_closed(self):
        self.wait.until(
            lambda d: "hidden"
            in d.find_element(*self.EDIT_MODAL).get_attribute("class")
        )

    def wait_for_edit_feedback(self) -> str:
        self.wait.until(
            lambda d: "hidden"
            not in d.find_element(*self.EDIT_FEEDBACK).get_attribute("class")
        )
        return self.driver.find_element(*self.EDIT_FEEDBACK).text.strip()

    def close_edit_modal(self):
        self.click(self.EDIT_CANCEL)
        self.wait_edit_modal_closed()

    def delete_task(self, title: str, confirm: bool = True):
        self.click_task_action(title, "Eliminar")
        alert = self.wait.until(EC.alert_is_present())
        if confirm:
            alert.accept()
        else:
            alert.dismiss()

    def open_profile_modal(self):
        self.click(self.OPEN_PROFILE_BTN)
        self.wait.until(
            lambda d: "hidden"
            not in (d.find_element(*self.PROFILE_MODAL).get_attribute("class") or "").split()
        )
        self.find_visible(self.PROFILE_MODAL)
        self.find_visible(self.CURRENT_PASSWORD)

    def get_profile_username(self) -> str:
        def _username_ready(d):
            el = d.find_element(*self.PROFILE_USERNAME)
            return el.is_displayed() and bool(el.text.strip())

        self.wait.until(_username_ready)
        return self.driver.find_element(*self.PROFILE_USERNAME).text.strip()

    def change_password(
        self,
        current_password: str,
        new_password: str,
        confirm_password: str,
    ):
        self.type_text(self.CURRENT_PASSWORD, current_password)
        self.type_text(self.NEW_PASSWORD, new_password)
        self.type_text(self.CONFIRM_PASSWORD, confirm_password)
        self.click(self.PROFILE_SUBMIT)

    def wait_for_profile_feedback(self, expected_substring: str | None = None) -> str:
        def _feedback_ready(d):
            el = d.find_element(*self.PROFILE_FEEDBACK)
            if not el.is_displayed():
                return False
            text = el.text.strip()
            if not text:
                return False
            if expected_substring is not None:
                return expected_substring in text
            return True

        self.wait.until(_feedback_ready)
        return self.driver.find_element(*self.PROFILE_FEEDBACK).text.strip()

    def close_profile_modal(self):
        self.click(self.CLOSE_PROFILE_MODAL)
        self.wait.until(EC.invisibility_of_element_located(self.PROFILE_MODAL))
