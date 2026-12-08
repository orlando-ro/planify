export function initProfile() {
    const openBtn = document.getElementById("open-profile-btn");
    const modal = document.getElementById("profile-modal");
    const closeBtn = document.getElementById("close-profile-modal");
    const cancelBtn = document.getElementById("cancel-profile-btn");
    const usernameEl = document.getElementById("profile-username");
    const form = document.getElementById("profile-password-form");
    const feedback = document.getElementById("profile-feedback");
    const currentPasswordInput = document.getElementById("current-password");
    const newPasswordInput = document.getElementById("new-password");
    const confirmPasswordInput = document.getElementById("confirm-password");

    if (!openBtn || !modal || !form) return;

    const clearFeedback = () => {
        if (!feedback) return;
        feedback.textContent = "";
        feedback.className = "feedback hidden";
    };

    const showFeedback = (message, isSuccess) => {
        if (!feedback) return;
        feedback.textContent = message;
        feedback.className = isSuccess ? "feedback alert-success" : "feedback alert-error";
    };

    const closeModal = () => {
        modal.classList.add("hidden");
        form.reset();
        clearFeedback();
    };

    const openModal = async () => {
        form.reset();
        clearFeedback();
        modal.classList.remove("hidden");

        try {
            const response = await fetch("/api/profile");
            if (response.ok) {
                const data = await response.json();
                if (usernameEl && data.username) {
                    usernameEl.textContent = data.username;
                }
            }
        } catch {
            // Mantiene el nombre inicial renderizado por la plantilla si falla la recarga
        }
    };

    openBtn.addEventListener("click", openModal);

    if (closeBtn) closeBtn.addEventListener("click", closeModal);
    if (cancelBtn) cancelBtn.addEventListener("click", closeModal);

    modal.addEventListener("click", (event) => {
        if (event.target === modal) closeModal();
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !modal.classList.contains("hidden")) {
            closeModal();
        }
    });

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        clearFeedback();

        const payload = {
            current_password: currentPasswordInput ? currentPasswordInput.value : "",
            new_password: newPasswordInput ? newPasswordInput.value : "",
            confirm_password: confirmPasswordInput ? confirmPasswordInput.value : "",
        };

        try {
            const response = await fetch("/api/profile/password", {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });

            const data = await response.json();

            if (!response.ok) {
                showFeedback(data.error || "Error al actualizar la contraseña.", false);
                return;
            }

            showFeedback(data.message || "Contraseña actualizada correctamente.", true);
            form.reset();
        } catch {
            showFeedback("Error de conexión con el servidor.", false);
        }
    });
}
