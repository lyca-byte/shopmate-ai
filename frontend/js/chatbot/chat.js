import { marked } from "https://cdn.jsdelivr.net/npm/marked/lib/marked.esm.js";
import DOMPurify from "https://cdn.jsdelivr.net/npm/dompurify@3.5.1/+esm";
import { createChatWidget } from "./chat-ui.js";
import { sendChatMessage } from "../api.js";
import {
    getSessionId,
    getConversationId,
    saveConversationId
} from "./chat-history.js";

export function initializeChatWidget() {
    const chatElements = createChatWidget();

    if (!chatElements) return;

    const {
        toggleButton,
        closeButton,
        panel,
        input,
        sendButton,
        messagesContainer
    } = chatElements;

    let isSending = false;

    function openChat() {
        panel.hidden = false;
        toggleButton.setAttribute("aria-expanded", "true");
        toggleButton.setAttribute("aria-label", "Close ShopMate AI chat");
        input.focus();
    }

    function closeChat() {
        panel.hidden = true;
        toggleButton.setAttribute("aria-expanded", "false");
        toggleButton.setAttribute("aria-label", "Open ShopMate AI chat");
    }

    function toggleChat() {
        if (panel.hidden) {
            openChat();
        } else {
            closeChat();
        }
    }

    function addMessage(message, type = "assistant-message") {
        const messageElement = document.createElement("div");
        messageElement.className = `chat-widget-message ${type}`;

        if (type === "assistant-message") {
            const parsedHTML = marked.parse(message, { breaks: true });
            messageElement.innerHTML = DOMPurify.sanitize(parsedHTML);
        } else {
            messageElement.textContent = message;
        }

        messagesContainer.appendChild(messageElement);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;

        return messageElement;
    }

    async function handleSendMessage() {
        const message = input.value.trim();

        if (!message || isSending) return;

        isSending = true;
        input.disabled = true;
        sendButton.disabled = true;

        addMessage(message, "user-message");
        input.value = "";

        const typingIndicator = addMessage(
            "ShopMate AI is thinking...",
            "typing-indicator"
        );

        try {
            const response = await sendChatMessage({
                message,
                session_id: getSessionId(),
                conversation_id: getConversationId()
            });

            if (response.conversation_id) {
                saveConversationId(response.conversation_id);
            }

            typingIndicator.remove();

            addMessage(
                response.answer || "Sorry, I could not generate a response."
            );
        } catch (error) {
            typingIndicator.remove();

            addMessage(
                error.message || "An unexpected error occurred.",
                "error-message"
            );
        } finally {
            isSending = false;
            input.disabled = false;
            sendButton.disabled = false;
            input.focus();
        }
    }

    toggleButton.addEventListener("click", toggleChat);
    closeButton.addEventListener("click", closeChat);

    document.querySelectorAll("[data-open-chat]").forEach((button) => {
        button.addEventListener("click", openChat);
    });

    sendButton.addEventListener("click", handleSendMessage);

    input.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            handleSendMessage();
        }
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !panel.hidden) {
            closeChat();
        }
    });
}