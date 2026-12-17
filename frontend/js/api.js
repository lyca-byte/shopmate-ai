import { API_BASE_URL } from "./config.js";
// Handles HTTP requests to the ShopMate AI backend.
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    let response;
    try {
        response = await fetch(url, {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...options.headers
            }
        });
    } catch (error) {
        throw new Error(
            "Unable to connect to ShopMate AI backend. " +
            "Please check whether the backend server is running."
        );
    }

    let data;
    try {
        data = await response.json();
    } catch (error) {
        throw new Error("Invalid response received from backend.");
    }

    if (!response.ok) {
        const message =
            data.detail || "An unexpected API error occurred.";

        throw new Error(message);
    }

    return data;
}


/**
 * Retrieves products with optional filters and pagination.
 *
 * @param {Object} params
 * @param {string|null} params.category
 * @param {number} params.min_price
 * @param {number} params.max_price
 * @param {number} params.page
 * @param {number} params.page_size
 */
export async function getProducts({
    category = null,
    min_price = null,
    max_price = null,
    page = 1,
    page_size = 10
} = {}) {

    const params = new URLSearchParams({
        page: String(page),
        page_size: String(page_size)
    });

    if (category) {
        params.set("category", category);
    }

    if (min_price !== null) {
        params.set("min_price", String(min_price));
    }

    if (max_price !== null) {
        params.set("max_price", String(max_price));
    }

    return apiRequest(`/products?${params.toString()}`);
}

/**
 * Searches products by name.
 *
 * @param {string} query
 * @param {number} page
 * @param {number} page_size
 */
export async function searchProducts(
    query,
    page = 1,
    page_size = 10
) {

    const params = new URLSearchParams({
        q: query,
        page: String(page),
        page_size: String(page_size)
    });

    return apiRequest(`/products/search?${params.toString()}`);
}

/**
 * Retrieves product details by ID.
 *
 * @param {string} productId
 */
export async function getProductById(productId) {
    return apiRequest(
        `/products/${encodeURIComponent(productId)}`
    );
}

// Retrieves available product categories.
export async function getCategories() {
    return apiRequest("/categories");
}


/**
 * Sends a message to the ShopMate AI chat endpoint.
 *
 * @param {Object} params
 * @param {string} params.message
 * @param {string} params.session_id
 * @param {string|null} params.conversation_id
 */
export async function sendChatMessage({
    message,
    session_id,
    conversation_id = null
}) {
    return apiRequest("/chat", {
        method: "POST",
        body: JSON.stringify({
            message,
            session_id,
            conversation_id
        })
    });
}
