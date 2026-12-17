
import { getProducts, searchProducts } from "../api.js";
import { createProductCard } from "./product-card.js";

/**
 * Displays a collection of products inside a container.
 */
function displayProducts(
    productContainer,
    products,
    detailPagePath = "pages/product-detail.html"
) {
    if (!products || products.length === 0) {
        const emptyMessage = document.createElement("p");
        emptyMessage.className = "loading-message";
        emptyMessage.textContent = "No products found.";

        productContainer.replaceChildren(emptyMessage);
        return;
    }

    const productElements = document.createDocumentFragment();

    products.forEach((product) => {
        const productCard = createProductCard(
            product,
            detailPagePath
        );

        productElements.appendChild(productCard);
    });

    productContainer.replaceChildren(productElements);
}

/**
 * Loads and displays all products on the Products page.
 */
export async function initializeProductCatalog() {
    const productContainer = document.getElementById("product-list");

    if (!productContainer) {
        return;
    }

    const loadingMessage = document.createElement("p");
    loadingMessage.className = "loading-message";
    loadingMessage.textContent = "Loading products...";

    productContainer.replaceChildren(loadingMessage);

    try {
        const response = await getProducts({
            page: 1,
            page_size: 40
        });

        displayProducts(
            productContainer,
            response.items,
            "product-detail.html"
        );

    } catch (error) {
        console.error("Failed to load product catalog:", error);

        const errorMessage = document.createElement("p");
        errorMessage.className = "loading-message";
        errorMessage.textContent =
            "Unable to load products. Please try again later.";

        productContainer.replaceChildren(errorMessage);
    }
}

/**
 * Loads and displays featured products on the homepage.
 */
export async function initializeFeaturedProducts() {
    const productContainer = document.getElementById("featured-products");

    if (!productContainer) {
        return;
    }

    const loadingMessage = document.createElement("p");
    loadingMessage.className = "loading-message";
    loadingMessage.textContent = "Loading featured products...";

    productContainer.replaceChildren(loadingMessage);

    try {
        const response = await getProducts({
            page: 1,
            page_size: 8
        });

        displayProducts(productContainer, response.items);

    } catch (error) {
        console.error("Failed to load featured products:", error);

        const errorMessage = document.createElement("p");
        errorMessage.className = "loading-message";
        errorMessage.textContent =
            "Unable to load featured products. Please try again later.";

        productContainer.replaceChildren(errorMessage);
    }
}

/**
 * Initializes the homepage product search form.
 */
export function initializeHomepageSearch() {
    const searchForm = document.getElementById("homepage-search-form");
    const searchInput = document.getElementById("homepage-search-input");
    const productContainer = document.getElementById("featured-products");

    if (!searchForm || !searchInput || !productContainer) {
        return;
    }

    searchForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const query = searchInput.value.trim();

        if (!query) {
            searchInput.focus();
            return;
        }

        const loadingMessage = document.createElement("p");
        loadingMessage.className = "loading-message";
        loadingMessage.textContent = "Searching products...";

        productContainer.replaceChildren(loadingMessage);

        try {
            const response = await searchProducts(query, 1, 8);

            displayProducts(productContainer, response.items);

        } catch (error) {
            console.error("Product search failed:", error);

            const errorMessage = document.createElement("p");
            errorMessage.className = "loading-message";
            errorMessage.textContent =
                "Unable to search products. Please try again later.";

            productContainer.replaceChildren(errorMessage);
        }
    });
}
