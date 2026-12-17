import { initializeChatWidget } from "./chatbot/chat.js";
import {
    initializeFeaturedProducts,
    initializeHomepageSearch,
    initializeProductCatalog
} from "./products/product-list.js";
import {
    initializeProductDetail
} from "./products/product-detail.js";

document.addEventListener("DOMContentLoaded", () => {
    initializeFooter();
    initializeNavigation();
    initializeChatWidget();

    initializeFeaturedProducts();
    initializeHomepageSearch();
    initializeProductCatalog();
    initializeProductDetail();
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