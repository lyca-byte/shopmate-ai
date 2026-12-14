import { getProducts } from "../api.js";
import { createProductCard } from "./product-card.js";

//  * Loads and displays featured products on the homepage.
export async function initializeFeaturedProducts() {
    const productContainer = document.getElementById("featured-products");

    // Stop if the featured products container does not exist.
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

        const products = response.items;

        if (!products || products.length === 0) {
            const emptyMessage = document.createElement("p");
            emptyMessage.className = "loading-message";
            emptyMessage.textContent = "No products available at the moment.";

            productContainer.replaceChildren(emptyMessage);
            return;
        }

        const productElements = document.createDocumentFragment();

        products.forEach((product) => {
            const productCard = createProductCard(product);
            productElements.appendChild(productCard);
        });

        productContainer.replaceChildren(productElements);

    } catch (error) {
        console.error("Failed to load featured products:", error);

        const errorMessage = document.createElement("p");
        errorMessage.className = "loading-message";
        errorMessage.textContent =
            "Unable to load featured products. Please try again later.";

        productContainer.replaceChildren(errorMessage);
    }
}
