(() => {
    const assets = document.currentScript.dataset;
    let katexReady;
    let mermaidReady;
    let diagramId = 0;

    function loadScript(source) {
        return new Promise((resolve, reject) => {
            const script = document.createElement("script");
            script.src = source;
            script.onload = resolve;
            script.onerror = reject;
            document.head.append(script);
        });
    }

    function loadKaTeX() {
        if (!katexReady) {
            const stylesheet = document.createElement("link");
            stylesheet.rel = "stylesheet";
            stylesheet.href = assets.katexCss;
            document.head.append(stylesheet);
            katexReady = loadScript(assets.katex).then(() => window.katex);
        }
        return katexReady;
    }

    function loadMermaid() {
        if (!mermaidReady) {
            mermaidReady = loadScript(assets.mermaid).then(() => {
                window.mermaid.initialize({
                    startOnLoad: false,
                    securityLevel: "strict",
                    htmlLabels: false,
                    maxTextSize: 20000,
                    maxEdges: 200,
                    suppressErrorRendering: true,
                });
                return window.mermaid;
            });
        }
        return mermaidReady;
    }

    async function typesetMath(element) {
        try {
            const katex = await loadKaTeX();
            if (!element.isConnected) return;
            katex.render(element.textContent.trim(), element, {
                displayMode: element.classList.contains("block"),
                throwOnError: false,
                trust: false,
                maxExpand: 1000,
                maxSize: 20,
            });
        } catch {
            // The TeX source remains visible if loading fails.
        }
    }

    async function drawDiagram(code) {
        const source = code.textContent.trim();
        const fallback = code.closest("pre");
        try {
            // Site settings govern every diagram. Directive/frontmatter examples remain code.
            if (source.startsWith("---") || source.includes("%%{")) return;
            const mermaid = await loadMermaid();
            if (!code.isConnected) return;
            const { svg } = await mermaid.render(`publication-diagram-${++diagramId}`, source);
            const figure = document.createElement("figure");
            figure.className = "publication-diagram";
            figure.innerHTML = svg;
            fallback.replaceWith(figure);
        } catch {
            if (!code.isConnected) return;
            const error = document.createElement("p");
            error.textContent = "Диаграмма недоступна. Ниже её исходный текст.";
            fallback.before(error);
        }
    }

    function enhanceMarkdown(root) {
        root.querySelectorAll(".math:not([data-enhanced])").forEach(element => {
            element.dataset.enhanced = "";
            typesetMath(element);
        });
        root.querySelectorAll("pre > .language-mermaid:not([data-enhanced])").forEach(code => {
            code.dataset.enhanced = "";
            drawDiagram(code);
        });
    }

    document.addEventListener("publication:rendered", event => enhanceMarkdown(event.target));
    document.querySelectorAll("[data-enhanced-markdown]").forEach(enhanceMarkdown);
})();
