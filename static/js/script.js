document.addEventListener("DOMContentLoaded", function () {
    // Back to Top Button Logic
    const backToTopBtn = document.getElementById("backToTop");

    if (backToTopBtn) {
        window.addEventListener("scroll", function () {
            if (window.scrollY > 300) {
                backToTopBtn.classList.add("show");
                backToTopBtn.style.display = "flex";
            } else {
                backToTopBtn.classList.remove("show");
                backToTopBtn.style.display = "none";
            }
        });

        backToTopBtn.addEventListener("click", function () {
            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });
        });
    }
});