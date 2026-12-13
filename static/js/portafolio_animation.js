document.addEventListener("DOMContentLoaded", () => {
    const scene = document.getElementById("diem-folder-scene");
    const folderBtn = document.getElementById("diem-folder-unit");
    if (!scene || !folderBtn) return;

    folderBtn.addEventListener("click", () => {
        // Pulso sutil de escala (0.97 -> 1)
        folderBtn.classList.remove("diem-folder-pulse");
        void folderBtn.offsetWidth;
        folderBtn.classList.add("diem-folder-pulse");

        // Reinicio inmediato de un ciclo completo de apertura desde 0.0s
        scene.classList.remove("diem-folder-is-playing");
        void scene.offsetWidth;
        scene.classList.add("diem-folder-is-playing");
    });
});