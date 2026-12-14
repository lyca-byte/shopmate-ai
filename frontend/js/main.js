import { initializeChatWidget } from "./chatbot/chat.js";
import { initializeFeaturedProducts } from "./products/product-list.js";

document.addEventListener("DOMContentLoaded", () => {
    initializeFooter();
    initializeNavigation();
    initializeChatWidget();
    initializeFeaturedProducts();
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