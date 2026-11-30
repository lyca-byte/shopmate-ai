
document.addEventListener("DOMContentLoaded", () => {
    initializeFooter();
    initializeNavigation();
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
