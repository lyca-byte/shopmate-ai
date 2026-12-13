
import { createChatWidget } from "./chat-ui.js";

export function initializeChatWidget() {
    const chatElements = createChatWidget();

    if (!chatElements) {
        return;
    }

    const {
        toggleButton,
        closeButton,
        panel
    } = chatElements;

    function openChat() {
        panel.hidden = false;
        toggleButton.setAttribute("aria-expanded", "true");
        toggleButton.setAttribute(
            "aria-label",
            "Close ShopMate AI chat"
        );
    }

    function closeChat() {
        panel.hidden = true;
        toggleButton.setAttribute("aria-expanded", "false");
        toggleButton.setAttribute(
            "aria-label",
            "Open ShopMate AI chat"
        );
    }

    function toggleChat() {
        if (panel.hidden) {
            openChat();
        } else {
            closeChat();
        }
    }

    // Floating chat button
    toggleButton.addEventListener("click", toggleChat);

    // Close button
    closeButton.addEventListener("click", closeChat);

    // Homepage buttons that open the chat widget
    document.querySelectorAll("[data-open-chat]").forEach((button) => {
        button.addEventListener("click", openChat);
    });

    // Close chat using Escape key
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !panel.hidden) {
            closeChat();
        }
    });
}
