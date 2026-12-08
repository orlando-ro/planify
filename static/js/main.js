import { initCategories } from "./categories.js";
import { initCreateTask } from "./create.js";
import { initDeleteTask } from "./delete.js";
import { initListTasks } from "./list.js";
import { initProfile } from "./profile.js";
import { initUpdateTask } from "./update.js";

document.addEventListener("DOMContentLoaded", () => {
    initCategories();
    initCreateTask();
    initUpdateTask();
    initDeleteTask();
    initListTasks();
    initProfile();
});
