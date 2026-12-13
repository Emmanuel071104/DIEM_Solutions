document.addEventListener("DOMContentLoaded", () => {
    const widget = document.getElementById("hero-pipeline");
    if (!widget) return;

    const nodes = Array.from(widget.querySelectorAll("[data-xray-node]"));
    const xrayTag = document.getElementById("xray-tag");
    const xrayText = document.getElementById("xray-text");
    const xrayBox = document.getElementById("xray-panel");

    if (!nodes.length || !xrayTag || !xrayText) return;

    let currentIndex = 0;
    let autoPlayTimer = null;
    let isPaused = false;

    function activateNode(index) {
        nodes.forEach((node, i) => {
            node.classList.toggle("is-active", i === index);
        });

        const target = nodes[index];
        const tag = target.getAttribute("data-xray-title") || "";
        const desc = target.getAttribute("data-xray-desc") || "";

        if (xrayBox) {
            xrayBox.classList.remove("xray-flash");
            void xrayBox.offsetWidth; // Reinicia transición suave
            xrayBox.classList.add("xray-flash");
        }

        xrayTag.textContent = tag;
        xrayText.textContent = desc;
        currentIndex = index;
    }

    function startAutoPlay() {
        stopAutoPlay();
        autoPlayTimer = setInterval(() => {
            if (!isPaused) {
                const nextIndex = (currentIndex + 1) % nodes.length;
                activateNode(nextIndex);
            }
        }, 3000);
    }

    function stopAutoPlay() {
        if (autoPlayTimer) {
            clearInterval(autoPlayTimer);
            autoPlayTimer = null;
        }
    }

    nodes.forEach((node, index) => {
        node.addEventListener("mouseenter", () => {
            isPaused = true;
            activateNode(index);
        });

        node.addEventListener("click", () => {
            isPaused = true;
            activateNode(index);
        });

        node.addEventListener("focus", () => {
            isPaused = true;
            activateNode(index);
        });
    });

    widget.addEventListener("mouseleave", () => {
        isPaused = false;
    });

    // Inicializa en el primer nodo y arranca el ciclo de 3s
    activateNode(0);
    startAutoPlay();
});