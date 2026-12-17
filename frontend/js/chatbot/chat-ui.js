export function createChatWidget() {
    // Prevent duplicate widget initialization.
    if (document.getElementById("shopmate-chat-widget")) {
        return null;
    }

    const widget = document.createElement("div");
    widget.id = "shopmate-chat-widget";
    widget.className = "chat-widget";

    widget.innerHTML = `
        <section
            class="chat-widget-panel"
            id="chat-widget-panel"
            role="dialog"
            aria-label="ShopMate AI Assistant"
            aria-modal="false"
            hidden
        >
            <header class="chat-widget-header">
                <div class="chat-widget-heading">
                    <div class="chat-widget-avatar" aria-hidden="true">
                        <svg viewBox="0 0 24 24">
                            <path d="M12 3C7.03 3 3 6.58 3 11c0 2.1.91 4.01 2.42 5.43L5 21l4.85-2.13c.69.19 1.41.29 2.15.29 4.97 0 9-3.58 9-8s-4.03-8.16-9-8.16Z"/>
                            <path d="M8 11h.01M12 11h.01M16 11h.01"/>
                        </svg>
                    </div>

                    <div>
                        <h2>ShopMate AI</h2>
                        <p>Your AI Shopping Assistant</p>
                    </div>
                </div>

                <button
                    type="button"
                    class="chat-widget-close"
                    id="chat-widget-close"
                    aria-label="Close chat"
                    title="Close chat"
                >
                    &times;
                </button>
            </header>

            <div
                class="chat-widget-messages"
                id="chat-widget-messages"
                role="log"
                aria-live="polite"
                aria-relevant="additions"
            >
                <div class="chat-widget-message assistant-message">Hello! I'm ShopMate AI. How can I help you find the right product?</div>
            </div>

            <div class="chat-widget-composer">
                <input
                    type="text"
                    id="chat-widget-input"
                    placeholder="Ask about products..."
                    aria-label="Chat message"
                    autocomplete="off"
                >

                <button
                    type="button"
                    id="chat-widget-send"
                    aria-label="Send message"
                    title="Send message"
                >
                    <span aria-hidden="true">&#10148;</span>
                </button>
            </div>
        </section>

        <button
            type="button"
            class="chat-widget-toggle"
            id="chat-widget-toggle"
            aria-label="Open ShopMate AI chat"
            aria-expanded="false"
            aria-controls="chat-widget-panel"
            title="Chat with ShopMate AI"
        >
            <svg class="chat-widget-icon" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H5l1.8-3.6A7.5 7.5 0 1 1 20 11.5Z"/>
                <path d="M8 11.5h.01M12 11.5h.01M16 11.5h.01"/>
            </svg>
        </button>
    `;

    document.body.appendChild(widget);

    return {
        widget,
        toggleButton: widget.querySelector("#chat-widget-toggle"),
        closeButton: widget.querySelector("#chat-widget-close"),
        panel: widget.querySelector("#chat-widget-panel"),
        input: widget.querySelector("#chat-widget-input"),
        sendButton: widget.querySelector("#chat-widget-send"),
        messagesContainer: widget.querySelector("#chat-widget-messages")
    };
}