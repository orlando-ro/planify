export function initCategories() {
    const form = document.getElementById("category-form");
    const nameInput = document.getElementById("category-name");
    const feedback = document.getElementById("category-feedback");

    if (!form) return;

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        clearFeedback(feedback);

        const name = nameInput ? nameInput.value.trim() : "";

        try {
            const response = await fetch("/api/categories", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ name }),
            });

            const data = await response.json();

            if (!response.ok) {
                showFeedback(feedback, data.error || "Error al crear la categoría.", true);
                return;
            }

            form.reset();
            await loadCategories();
            showFeedback(feedback, `Categoría "${data.name}" creada correctamente.`, false);
        } catch {
            showFeedback(feedback, "Error de conexión con el servidor.", true);
        }
    });

    loadCategories();
}

export async function loadCategories() {
    const listContainer = document.getElementById("category-list");
    const feedback = document.getElementById("category-feedback");

    try {
        const response = await fetch("/api/categories");
        if (!response.ok) {
            return [];
        }

        const categories = await response.json();

        renderCategoryChips(listContainer, categories, feedback);
        populateCategorySelect(document.getElementById("task-category"), categories, "Sin categoría");
        populateCategorySelect(document.getElementById("edit-category"), categories, "Sin categoría");
        populateCategorySelect(document.getElementById("filter-category"), categories, "Todas las categorías");

        document.dispatchEvent(new CustomEvent("categoriesUpdated", { detail: categories }));
        return categories;
    } catch {
        return [];
    }
}

function renderCategoryChips(container, categories, feedback) {
    if (!container) return;

    container.innerHTML = "";

    if (!categories || categories.length === 0) {
        const empty = document.createElement("p");
        empty.className = "category-empty";
        empty.textContent = "Aún no tienes categorías.";
        container.append(empty);
        return;
    }

    categories.forEach((category) => {
        const chip = document.createElement("span");
        chip.className = "category-chip";
        chip.dataset.categoryId = String(category.id);

        const label = document.createElement("span");
        label.className = "category-chip-name";
        label.textContent = category.name;

        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "btn-delete-category";
        deleteBtn.setAttribute("aria-label", `Eliminar categoría ${category.name}`);
        deleteBtn.title = "Eliminar categoría";
        deleteBtn.textContent = "×";
        deleteBtn.addEventListener("click", () => handleDeleteCategory(category, feedback));

        chip.append(label, deleteBtn);
        container.append(chip);
    });
}

function populateCategorySelect(selectEl, categories, defaultLabel) {
    if (!selectEl) return;

    const previousValue = selectEl.value;
    selectEl.innerHTML = "";

    const defaultOption = document.createElement("option");
    defaultOption.value = "";
    defaultOption.textContent = defaultLabel;
    selectEl.append(defaultOption);

    categories.forEach((category) => {
        const option = document.createElement("option");
        option.value = String(category.id);
        option.textContent = category.name;
        selectEl.append(option);
    });

    const hasPrevious = categories.some((category) => String(category.id) === String(previousValue));
    selectEl.value = hasPrevious ? previousValue : "";
}

async function handleDeleteCategory(category, feedback) {
    clearFeedback(feedback);

    try {
        const response = await fetch(`/api/categories/${category.id}`, {
            method: "DELETE",
        });

        const data = await response.json();

        if (!response.ok) {
            showFeedback(feedback, data.error || "Error al eliminar la categoría.", true);
            return;
        }

        await loadCategories();
        document.dispatchEvent(new CustomEvent("tasksUpdated"));
        showFeedback(feedback, data.message || "Categoría eliminada correctamente.", false);
    } catch {
        showFeedback(feedback, "Error de conexión con el servidor.", true);
    }
}

function clearFeedback(element) {
    if (!element) return;
    element.textContent = "";
    element.className = "feedback hidden";
}

function showFeedback(element, message, isError) {
    if (!element) return;
    element.textContent = message;
    element.className = `feedback ${isError ? "alert-error" : "alert-success"}`;
}
