
const SESSION_ID_KEY = "shopmate_session_id";
const CONVERSATION_ID_KEY = "shopmate_conversation_id";

/**
 * Retrieves the current session ID.
 * Creates a new UUID if one does not exist.
 */
export function getSessionId() {
    let sessionId = localStorage.getItem(SESSION_ID_KEY);

    if (!sessionId) {
        sessionId = crypto.randomUUID();
        localStorage.setItem(SESSION_ID_KEY, sessionId);
    }

    return sessionId;
}

/**
 * Retrieves the current conversation ID.
 */
export function getConversationId() {
    return localStorage.getItem(CONVERSATION_ID_KEY);
}

/**
 * Saves the conversation ID returned by the backend.
 *
 * @param {string} conversationId
 */
export function saveConversationId(conversationId) {
    if (!conversationId) return;

    localStorage.setItem(CONVERSATION_ID_KEY, conversationId);
}

/**
 * Clears the current conversation ID.
 * The session ID remains unchanged.
 */
export function clearConversationId() {
    localStorage.removeItem(CONVERSATION_ID_KEY);
}
