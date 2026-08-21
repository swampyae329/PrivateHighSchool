document.addEventListener("DOMContentLoaded", function () {
    const navbar = document.querySelector(".school-navbar");
    const topbarWrapper = document.querySelector(".topbar-wrapper");
    let isScrollingTimer;

    function handleScroll() {
        const currentScroll = window.scrollY || document.documentElement.scrollTop;
        const topbarHeight = topbarWrapper ? topbarWrapper.offsetHeight : 46;

        // 1. Sticky Navbar & Hide Topbar Logic
        if (currentScroll >= topbarHeight) {
            if (!navbar.classList.contains("is-fixed")) {
                navbar.classList.add("is-fixed");
                navbar.classList.add("scrolled");
                // Pad body dynamically to prevent layout jitter when navbar leaves the document flow
                document.body.style.paddingTop = navbar.offsetHeight + "px";
            }
        } else {
            if (navbar.classList.contains("is-fixed")) {
                navbar.classList.remove("is-fixed");
                navbar.classList.remove("scrolled");
                document.body.style.paddingTop = "0px";
            }
        }

        // 2. Hide Scrollbar Logic (Show while scrolling, hide when idle)
        document.body.classList.add("is-scrolling");
        document.documentElement.classList.add("is-scrolling");

        clearTimeout(isScrollingTimer);
        isScrollingTimer = setTimeout(function () {
            document.body.classList.remove("is-scrolling");
            document.documentElement.classList.remove("is-scrolling");
        }, 800);
    }

    // Attach scroll listener
    window.addEventListener("scroll", handleScroll, { passive: true });

    // Initialize state on page load
    handleScroll();
});

