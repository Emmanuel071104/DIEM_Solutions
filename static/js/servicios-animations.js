document.addEventListener("DOMContentLoaded", () => {
    // ======================================================================
    // 1. INTERACTIVIDAD PIPELINE POWER BI
    // ======================================================================
    const pbiRoot = document.getElementById("pbi-anim-widget");
    if (pbiRoot) {
        const datasets = {
            "all|Todos":   { margin: "+24.8%", revenue: "$4.82M", bars: [35, 45, 40, 54] },
            "all|Q1":      { margin: "+21.4%", revenue: "$1.45M", bars: [28, 34, 39, 43] },
            "all|Q2":      { margin: "+25.2%", revenue: "$1.68M", bars: [36, 42, 48, 51] },
            "all|Q3":      { margin: "+27.9%", revenue: "$1.69M", bars: [41, 46, 44, 56] },

            "erp|Todos":   { margin: "+26.1%", revenue: "$3.10M", bars: [44, 48, 51, 55] },
            "erp|Q1":      { margin: "+23.0%", revenue: "$0.95M", bars: [32, 36, 40, 44] },
            "erp|Q2":      { margin: "+26.8%", revenue: "$1.08M", bars: [40, 44, 49, 52] },
            "erp|Q3":      { margin: "+28.4%", revenue: "$1.07M", bars: [45, 47, 50, 56] },

            "excel|Todos": { margin: "+19.5%", revenue: "$0.94M", bars: [26, 31, 29, 38] },
            "excel|Q1":    { margin: "+18.1%", revenue: "$0.29M", bars: [20, 24, 27, 30] },
            "excel|Q2":    { margin: "+19.9%", revenue: "$0.33M", bars: [25, 29, 32, 35] },
            "excel|Q3":    { margin: "+20.6%", revenue: "$0.32M", bars: [28, 30, 34, 39] },

            "api|Todos":   { margin: "+29.3%", revenue: "$0.78M", bars: [30, 39, 47, 56] },
            "api|Q1":      { margin: "+24.7%", revenue: "$0.21M", bars: [22, 28, 35, 41] },
            "api|Q2":      { margin: "+29.8%", revenue: "$0.27M", bars: [31, 38, 45, 52] },
            "api|Q3":      { margin: "+33.1%", revenue: "$0.30M", bars: [36, 43, 50, 57] }
        };

        let activeSource = "all";
        let activePeriod = "Todos";
        let currentHeights = [35, 45, 40, 54];
        let animFrameId = null;

        const marginEl = pbiRoot.querySelector("#pbi-kpi-margin");
        const revenueEl = pbiRoot.querySelector("#pbi-kpi-revenue");
        const barEls = [0, 1, 2, 3].map((i) => pbiRoot.querySelector(`#pbi-bar-${i}`));
        const pathEls = [0, 1, 2].map((i) => pbiRoot.querySelector(`#pbi-path-${i}`));
        const particleEls = [0, 1, 2].map((i) => pbiRoot.querySelector(`#pbi-particle-${i}`));
        const sourceGroups = Array.from(pbiRoot.querySelectorAll("[data-pbi-source]"));
        const filterBtns = Array.from(pbiRoot.querySelectorAll("[data-pbi-period]"));

        function animateBars(targetHeights) {
            if (animFrameId) cancelAnimationFrame(animFrameId);
            const startHeights = [...currentHeights];
            const startTime = performance.now();
            const duration = 320;
            const baselineY = 201;

            function step(now) {
                const progress = Math.min((now - startTime) / duration, 1);
                const eased = 1 - Math.pow(1 - progress, 3);

                targetHeights.forEach((targetH, idx) => {
                    const h = startHeights[idx] + (targetH - startHeights[idx]) * eased;
                    currentHeights[idx] = h;
                    if (barEls[idx]) {
                        barEls[idx].setAttribute("height", h.toFixed(1));
                        barEls[idx].setAttribute("y", (baselineY - h).toFixed(1));
                    }
                });

                if (progress < 1) {
                    animFrameId = requestAnimationFrame(step);
                }
            }
            animFrameId = requestAnimationFrame(step);
        }

        function renderPbiState() {
            const key = `${activeSource}|${activePeriod}`;
            const data = datasets[key] || datasets["all|Todos"];

            if (marginEl) marginEl.textContent = data.margin;
            if (revenueEl) revenueEl.textContent = data.revenue;
            animateBars(data.bars);

            sourceGroups.forEach((group, idx) => {
                const src = group.getAttribute("data-pbi-source");
                const isSelected = activeSource === src;
                group.classList.toggle("pbi-anim-selected", isSelected);

                if (pathEls[idx]) {
                    pathEls[idx].classList.toggle("pbi-anim-line-active", isSelected);
                }
                if (particleEls[idx]) {
                    particleEls[idx].style.opacity = (activeSource === "all" || isSelected) ? "1" : "0.18";
                }
            });

            filterBtns.forEach((btn) => {
                btn.classList.toggle("pbi-anim-is-active", btn.getAttribute("data-pbi-period") === activePeriod);
            });
        }

        sourceGroups.forEach((group) => {
            group.addEventListener("click", () => {
                const clicked = group.getAttribute("data-pbi-source");
                activeSource = (activeSource === clicked) ? "all" : clicked;
                renderPbiState();
            });
        });

        filterBtns.forEach((btn) => {
            btn.addEventListener("click", () => {
                activePeriod = btn.getAttribute("data-pbi-period") || "Todos";
                renderPbiState();
            });
        });
    }

    // ======================================================================
    // 2. SIMULACIÓN iFLOW SAP CLOUD INTEGRATION (CPI)
    // ======================================================================
    const sapRoot = document.getElementById("sap-anim-widget");
    if (sapRoot) {
        const packet = sapRoot.querySelector("#sap-packet");
        const packetBg = sapRoot.querySelector("#sap-packet-bg");
        const packetLabel = sapRoot.querySelector("#sap-packet-label");
        const stepMapping = sapRoot.querySelector("#sap-step-mapping");
        const stepRouter = sapRoot.querySelector("#sap-step-router");
        const destErp = sapRoot.querySelector("#sap-dest-erp");
        const destSftp = sapRoot.querySelector("#sap-dest-sftp");
        const countEl = sapRoot.querySelector("#sap-anim-count");
        const logEl = sapRoot.querySelector("#sap-anim-log");
        const triggerBtn = sapRoot.querySelector("#sap-anim-trigger");

        // Cables SVG reales para seguir la trayectoria exacta
        const svgLines = sapRoot.querySelectorAll("svg line");
        const svgPaths = sapRoot.querySelectorAll("svg path");
        const wireIn = svgLines[0] || null;
        const wireErp = svgPaths[0] || null;
        const wireSftp = svgPaths[1] || null;

        let processedCount = 1420;
        let cycleIndex = 0;
        let isAnimating = false;
        let loopTimeout = null;
        let activeRaf = null;

        function setPacketTag(text, width) {
            if (packetLabel) packetLabel.textContent = text;
            if (packetBg) {
                packetBg.setAttribute("width", String(width));
                packetBg.setAttribute("x", String(-width / 2));
            }
        }

        function setWireActive(wireEl, active) {
            if (!wireEl) return;
            wireEl.setAttribute("stroke", active ? "#000000" : "#D1D5DB");
            wireEl.setAttribute("stroke-width", active ? "2.2" : "1.5");
        }

        function clearHighlights() {
            [stepMapping, stepRouter].forEach((el) => el && el.classList.remove("sap-anim-step-lit"));
            [destErp, destSftp].forEach((el) => el && el.classList.remove("sap-anim-dest-lit"));
            [wireIn, wireErp, wireSftp].forEach((w) => setWireActive(w, false));
        }

        function tweenMove(fromX, fromY, toX, toY, duration) {
            return new Promise((resolve) => {
                const start = performance.now();
                function frame(now) {
                    const t = Math.min((now - start) / duration, 1);
                    const eased = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
                    const x = fromX + (toX - fromX) * eased;
                    const y = fromY + (toY - fromY) * eased;
                    if (packet) packet.setAttribute("transform", `translate(${x.toFixed(1)}, ${y.toFixed(1)})`);
                    if (t < 1) {
                        activeRaf = requestAnimationFrame(frame);
                    } else {
                        resolve();
                    }
                }
                activeRaf = requestAnimationFrame(frame);
            });
        }

        function tweenAlongPath(pathEl, duration) {
            return new Promise((resolve) => {
                if (!pathEl || typeof pathEl.getTotalLength !== "function") {
                    resolve();
                    return;
                }
                const totalLen = pathEl.getTotalLength();
                const start = performance.now();
                function frame(now) {
                    const t = Math.min((now - start) / duration, 1);
                    const eased = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
                    const pt = pathEl.getPointAtLength(eased * totalLen);
                    if (packet) packet.setAttribute("transform", `translate(${pt.x.toFixed(1)}, ${pt.y.toFixed(1)})`);
                    if (t < 1) {
                        activeRaf = requestAnimationFrame(frame);
                    } else {
                        resolve();
                    }
                }
                activeRaf = requestAnimationFrame(frame);
            });
        }

        function wait(ms) {
            return new Promise((resolve) => setTimeout(resolve, ms));
        }

        async function runFlow(isManual) {
            if (isAnimating) return;
            isAnimating = true;
            if (loopTimeout) clearTimeout(loopTimeout);

            const speed = isManual ? 1.5 : 1.8;
            // Alterna 1 a 1 entre SAP S/4HANA y Logística/SFTP tanto en automático como en clic manual
            const routeToSftp = (cycleIndex % 2 === 1);
            cycleIndex++;

            clearHighlights();
            setPacketTag("[JSON]", 56);
            if (packet) {
                packet.setAttribute("transform", "translate(64, 98)");
                packet.setAttribute("opacity", "1");
            }

            // 1. Origen -> Entrada a SAP CPI sobre el cable
            setWireActive(wireIn, true);
            if (logEl) logEl.textContent = "POST /api/order (JSON) → Recibiendo payload...";
            await tweenMove(64, 98, 176, 98, 520 * speed);
            setWireActive(wireIn, false);

            // 2. Entrada -> Message Mapping (en el borde inferior para no tapar el título)
            await tweenMove(176, 98, 265, 96, 360 * speed);
            if (stepMapping) stepMapping.classList.add("sap-anim-step-lit");
            if (logEl) logEl.textContent = "POST /api/order (JSON) → Transformando esquema...";
            await wait(440 * speed);

            if (routeToSftp) {
                setPacketTag("[XML / ASN]", 76);
            } else {
                setPacketTag("[XML / IDoc]", 80);
            }
            await wait(300 * speed);
            if (stepMapping) stepMapping.classList.remove("sap-anim-step-lit");

            // 3. Message Mapping -> Content Router
            if (stepRouter) stepRouter.classList.add("sap-anim-step-lit");
            await tweenMove(265, 96, 265, 162, 420 * speed);
            if (logEl) {
                logEl.textContent = routeToSftp
                    ? "Content Router → Ruta: Logística / SFTP..."
                    : "Content Router → Ruta: SAP S/4HANA (ERP)...";
            }
            await wait(340 * speed);
            if (stepRouter) stepRouter.classList.remove("sap-anim-step-lit");

            // 4. Content Router -> Salida exacta por la curva SVG correspondiente
            if (routeToSftp) {
                await tweenMove(265, 162, 354, 146, 280 * speed);
                setWireActive(wireSftp, true);
                await tweenAlongPath(wireSftp, 560 * speed);
                await tweenMove(402, 146, 442, 146, 220 * speed);
                if (destSftp) destSftp.classList.add("sap-anim-dest-lit");
                if (logEl) logEl.textContent = "200 OK · Orden despachada a Logística / SFTP (XML)";
            } else {
                await tweenMove(265, 162, 354, 132, 280 * speed);
                setWireActive(wireErp, true);
                await tweenAlongPath(wireErp, 620 * speed);
                await tweenMove(402, 52, 442, 52, 220 * speed);
                if (destErp) destErp.classList.add("sap-anim-dest-lit");
                if (logEl) logEl.textContent = "200 OK · Orden sincronizada en SAP S/4HANA (IDoc)";
            }

            processedCount += 1;
            if (countEl) countEl.textContent = processedCount.toLocaleString("en-US");

            await wait(650 * speed);
            if (packet) packet.setAttribute("opacity", "0");
            clearHighlights();
            isAnimating = false;

            if (loopTimeout) clearTimeout(loopTimeout);
            loopTimeout = setTimeout(() => runFlow(false), 2200);
        }

        if (triggerBtn) {
            triggerBtn.addEventListener("click", () => {
                if (isAnimating) {
                    if (activeRaf) cancelAnimationFrame(activeRaf);
                    isAnimating = false;
                }
                runFlow(true);
            });
        }

        setTimeout(() => runFlow(false), 800);
    }
});
