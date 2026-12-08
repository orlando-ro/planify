import { initCategories } from "./categories.js";
import { initCreateTask } from "./create.js";
import { initDeleteTask } from "./delete.js";
import { initListTasks } from "./list.js";
import { initProfile } from "./profile.js";
import { initSummary } from "./summary.js";
import { initUpdateTask } from "./update.js";

document.addEventListener("DOMContentLoaded", () => {
    initSummary();
    initCategories();
    initCreateTask();
    initUpdateTask();
    initDeleteTask();
    initListTasks();
    initProfile();
});
