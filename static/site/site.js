document.body.classList.remove("no-js");

const menuButton = document.querySelector(".menu-tool");
const navigation = document.querySelector(".site-nav");
const shareButton = document.querySelector(".share-tool");
const sharePanel = document.querySelector(".share-panel");
const shareInput = document.querySelector("#share-url");
const shareStatus = document.querySelector(".share-status");
const content = document.querySelector(".site-main");

function setMenuOpen(open) {
    navigation.classList.toggle("open", open);
    menuButton.setAttribute("aria-expanded", String(open));
}

menuButton.addEventListener("click", () => {
    setMenuOpen(menuButton.getAttribute("aria-expanded") !== "true");
});

document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    if (menuButton.getAttribute("aria-expanded") === "true") {
        setMenuOpen(false);
        menuButton.focus();
    }
    if (!sharePanel.hidden) {
        sharePanel.hidden = true;
        shareButton.focus();
    }
});

shareButton.addEventListener("click", async () => {
    const url = window.location.href.split("#")[0];
    try {
        await navigator.clipboard.writeText(url);
        sharePanel.hidden = true;
        shareStatus.textContent = "Ссылка скопирована";
    } catch {
        shareInput.value = url;
        sharePanel.hidden = false;
        shareInput.select();
    }
});

document.querySelector(".back-to-top").addEventListener("click", (event) => {
    event.preventDefault();
    content.scrollTop = 0;
    content.focus();
});

window.addEventListener("pagehide", () => {
    history.replaceState({ ...history.state, scrollTop: content.scrollTop }, "");
});

window.addEventListener("pageshow", (event) => {
    const navigationType = performance.getEntriesByType("navigation")[0]?.type;
    if (event.persisted || navigationType === "back_forward") {
        content.scrollTop = history.state?.scrollTop ?? 0;
    }
});
