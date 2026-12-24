const editorPanel = document.querySelector("#markdown-editor");
const contentField = document.querySelector("#id_content");
if (editorPanel && contentField && !contentField.readOnly) {
    const preview = document.querySelector("#markdown-result");
    const status = document.querySelector("#markdown-status");
    const csrf = document.querySelector("[name=csrfmiddlewaretoken]");
    const field = contentField.closest(".form-row");
    if (field) {
        field.after(editorPanel);
        const layout = document.createElement("div");
        layout.className = "markdown-editor-layout";
        field.before(layout);
        layout.append(field, editorPanel);
    }

    let timer;
    let pending;
    async function updatePreview() {
        pending?.abort();
        const controller = new AbortController();
        pending = controller;
        try {
            const response = await fetch(editorPanel.dataset.url, {
                method: "POST",
                headers: { "X-CSRFToken": csrf.value },
                body: new URLSearchParams({ content: contentField.value }),
                signal: controller.signal,
            });
            if (!response.ok || response.redirected) throw new Error("Preview unavailable");
            const { html } = await response.json();
            if (!controller.signal.aborted) {
                preview.innerHTML = html;
                preview.dispatchEvent(new Event("publication:rendered", { bubbles: true }));
                status.textContent = "";
            }
        } catch (error) {
            if (error.name !== "AbortError") status.textContent = "Предпросмотр недоступен.";
        }
    }
    contentField.addEventListener("input", () => {
        pending?.abort();
        clearTimeout(timer);
        timer = setTimeout(updatePreview, 300);
    });
    editorPanel.hidden = false;
    updatePreview();
}
