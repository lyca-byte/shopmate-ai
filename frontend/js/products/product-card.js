//  * Formats product prices into Indonesian Rupiah.
export function formatProductPrice(price) {
    return new Intl.NumberFormat("id-ID", {
        style: "currency",
        currency: "IDR",
        maximumFractionDigits: 0
    }).format(price);
}

/**
 * Creates a reusable product card element. *
 * @param {Object} product
 * @param {string} detailPagePath
 * @returns {HTMLElement}
 */
export function createProductCard(
    product,
    detailPagePath = "pages/product-detail.html"
) {
    const card = document.createElement("article");
    card.className = "product-card";

    const imageContainer = document.createElement("div");
    imageContainer.className = "product-card-image";

    // if (product.image_url) {
    //     const image = document.createElement("img");

    //     // image.src = product.image_url;
    //     const imageUrl = product.image_url.startsWith("/")
    //         ? `/frontend${product.image_url}`: product.image_url;
    //     image.src = imageUrl;
        
    //     image.alt = product.name;
    //     image.loading = "lazy";

    //     image.addEventListener("error", () => {
    //         image.remove();

    //         const fallback = document.createElement("div");
    //         fallback.className = "product-image-placeholder";
    //         fallback.textContent = "Image unavailable";

    //         imageContainer.appendChild(fallback);
    //     }, { once: true });

    //     imageContainer.appendChild(image);
    // } else {
    //     const fallback = document.createElement("div");
    //     fallback.className = "product-image-placeholder";
    //     fallback.textContent = "No image available";

    //     imageContainer.appendChild(fallback);
    // }

    if (product.image_url) {
    const image = document.createElement("img");

    const imageUrl = product.image_url.startsWith("/")
        ? `/frontend${product.image_url}`
        : product.image_url;

    image.src = imageUrl;
    image.alt = product.name;
    image.loading = "lazy";

    image.addEventListener("error", () => {
        image.remove();

        const placeholder = document.createElement("div");
        placeholder.className = "product-image-placeholder";

        imageContainer.appendChild(placeholder);
    }, { once: true });

    imageContainer.appendChild(image);
    } else {
        const placeholder = document.createElement("div");
        placeholder.className = "product-image-placeholder";

        imageContainer.appendChild(placeholder);
    }

    const content = document.createElement("div");
    content.className = "product-card-content";

    const brand = document.createElement("p");
    brand.className = "product-brand";
    brand.textContent = product.brand;

    const name = document.createElement("h3");
    name.textContent = product.name;

    const category = document.createElement("span");
    category.className = "product-category";
    category.textContent = product.category;

    const price = document.createElement("p");
    price.className = "product-price";
    price.textContent = formatProductPrice(product.price);

    const detailLink = document.createElement("a");
    detailLink.className = "product-detail-link";
    detailLink.href =
        `${detailPagePath}?id=${encodeURIComponent(product.id)}`;
    detailLink.textContent = "View Details";

    content.append(
        brand,
        name,
        category,
        price,
        detailLink
    );

    card.append(imageContainer, content);

    return card;
}
