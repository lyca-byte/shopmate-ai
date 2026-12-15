
import { initializeChatWidget } from "./chatbot/chat.js";

import {
    initializeFeaturedProducts,
    initializeHomepageSearch
} from "./products/product-list.js";

document.addEventListener("DOMContentLoaded", () => {
    initializeFooter();
    initializeNavigation();
    initializeChatWidget();

    initializeFeaturedProducts();
    initializeHomepageSearch();
});

function initializeFooter() {
    const yearElement = document.getElementById("current-year");

    if (yearElement) {
        yearElement.textContent = new Date().getFullYear();
    }
}

function initializeNavigation() {
    console.log("ShopMate AI frontend initialized.");
}