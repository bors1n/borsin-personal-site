const imageTools = document.querySelector("#publication-image-upload");
if (imageTools) {
    const fileInput = document.querySelector("#publication-image-file");
    const altInput = document.querySelector("#publication-image-alt");
    const coverInput = document.querySelector("#publication-image-cover");
    const status = document.querySelector("#publication-image-status");
    const content = document.querySelector("#id_content");
    const csrf = document.querySelector("[name=csrfmiddlewaretoken]");

    async function uploadImage(file) {
        const asCover = coverInput.checked;
        const fields = new FormData();
        fields.set("image", file);
        fields.set("alt", altInput.value);
        fields.set("cover", asCover ? "1" : "0");
        status.textContent = "Загружаем…";
        try {
            const response = await fetch(imageTools.dataset.upload, {
                method: "POST",
                headers: { "X-CSRFToken": csrf.value },
                body: fields,
            });
            const image = await response.json();
            if (!response.ok) throw new Error(image.error ?? "Не удалось загрузить изображение.");
            if (!asCover && content) {
                const alt = image.alt.replace(/[\[\]\\\r\n]/g, " ");
                content.setRangeText(
                    "\n![" + alt + "](" + image.url + ")\n",
                    content.selectionStart,
                    content.selectionEnd,
                    "end",
                );
                content.dispatchEvent(new Event("input", { bubbles: true }));
            }
            status.textContent = asCover ? "Обложка обновлена." : "Изображение добавлено.";
        } catch (error) {
            status.textContent = error instanceof SyntaxError
                ? "Не удалось загрузить изображение."
                : error.message;
        } finally {
            fileInput.value = "";
        }
    }

    fileInput.addEventListener("change", () => {
        if (fileInput.files[0]) uploadImage(fileInput.files[0]);
    });
    imageTools.addEventListener("dragover", event => event.preventDefault());
    imageTools.addEventListener("drop", event => {
        event.preventDefault();
        const file = event.dataTransfer.files[0];
        if (file) uploadImage(file);
    });
    content?.addEventListener("paste", event => {
        const image = [...event.clipboardData.files].find(file => file.type.startsWith("image/"));
        if (image) {
            event.preventDefault();
            uploadImage(image);
        }
    });
}
