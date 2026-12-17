import { getProductById } from "../api.js";
import { formatProductPrice } from "./product-card.js";

/**
 * Converts specification keys into readable labels.
 */
function formatSpecificationLabel(key) {
    return key
        .replace(/_/g, " ")
        .replace(/\b\w/g, (character) => character.toUpperCase());
}

/**
 * Creates a specification row.
 */
function createSpecificationRow(label, value) {
    const row = document.createElement("div");
    row.className = "specification-row";

    const labelElement = document.createElement("span");
    labelElement.className = "specification-label";
    labelElement.textContent = label;

    const valueElement = document.createElement("span");
    valueElement.className = "specification-value";
    
    if (typeof value === "object" && value !== null) {
        valueElement.textContent = Object.entries(value)
            .map(([key, item]) => {
                const formattedKey = formatSpecificationLabel(key);
                return `${formattedKey}: ${item}`;
            })
            .join(", ");
    } else if (typeof value === "boolean") {
        valueElement.textContent = value ? "Yes" : "No";
    } else {
        valueElement.textContent = String(value);
    }

    row.append(labelElement, valueElement);

    return row;
}

/**
 * Displays product details.
 */
function displayProductDetail(container, product) {
    const content = document.createElement("div");
    content.className = "product-detail-content";

    // White image placeholder.
    const imageContainer = document.createElement("div");
    imageContainer.className = "product-detail-image";

    const placeholder = document.createElement("div");
    placeholder.className = "product-image-placeholder";

    imageContainer.appendChild(placeholder);

    // Product information.
    const information = document.createElement("div");
    information.className = "product-detail-information";

    const brand = document.createElement("p");
    brand.className = "product-brand";
    brand.textContent = product.brand;

    const name = document.createElement("h2");
    name.textContent = product.name;

    const category = document.createElement("span");
    category.className = "product-category";
    category.textContent = product.category;

    const price = document.createElement("p");
    price.className = "product-price";
    price.textContent = formatProductPrice(product.price);

    const description = document.createElement("p");
    description.className = "product-description";
    description.textContent = product.description;

    information.append(
        brand,
        name,
        category,
        price,
        description
    );

    content.append(imageContainer, information);

    // Product specifications.
    const specificationsSection = document.createElement("section");
    specificationsSection.className = "product-specifications-section";

    const specificationsHeading = document.createElement("h3");
    specificationsHeading.textContent = "Product Specifications";

    const specificationsContainer = document.createElement("div");
    specificationsContainer.className = "product-specifications";

    Object.entries(product.specifications || {}).forEach(
        ([key, value]) => {
            if (value === null || value === undefined) {
                return;
            }

            specificationsContainer.appendChild(
                createSpecificationRow(
                    formatSpecificationLabel(key),
                    value
                )
            );
        }
    );

    specificationsSection.append(
        specificationsHeading,
        specificationsContainer
    );

    // Suitable for.
    const suitableSection = document.createElement("section");
    suitableSection.className = "product-suitable-section";

    const suitableHeading = document.createElement("h3");
    suitableHeading.textContent = "Suitable For";

    const suitableList = document.createElement("ul");
    suitableList.className = "product-suitable-list";

    (product.suitable_for || []).forEach((item) => {
        const listItem = document.createElement("li");
        listItem.textContent = item;
        suitableList.appendChild(listItem);
    });

    suitableSection.append(suitableHeading, suitableList);

    // Product ID and back link.
    const footer = document.createElement("div");
    footer.className = "product-detail-footer";

    const productId = document.createElement("p");
    productId.textContent = `Product ID: ${product.id}`;

    const backLink = document.createElement("a");
    backLink.href = "products.html";
    backLink.className = "product-detail-link";
    backLink.textContent = "Back to Products";

    footer.append(productId, backLink);

    container.replaceChildren(
        content,
        specificationsSection,
        suitableSection,
        footer
    );
}

/**
 * Initializes the Product Detail page.
 */
export async function initializeProductDetail() {
    const container = document.getElementById("product-detail");

    if (!container) {
        return;
    }

    const params = new URLSearchParams(window.location.search);
    const productId = params.get("id");

    if (!productId) {
        container.textContent =
            "Product ID was not provided. Please select a product first.";
        return;
    }

    const loadingMessage = document.createElement("p");
    loadingMessage.className = "loading-message";
    loadingMessage.textContent = "Loading product details...";

    container.replaceChildren(loadingMessage);

    try {
        const product = await getProductById(productId);

        displayProductDetail(container, product);

    } catch (error) {
        console.error("Failed to load product details:", error);

        const errorMessage = document.createElement("p");
        errorMessage.className = "loading-message";
        errorMessage.textContent =
            "Unable to load product details. Please try again later.";

        container.replaceChildren(errorMessage);
    }
}