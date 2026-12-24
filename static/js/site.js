const filterButtons = document.querySelectorAll(".category-chip");
const searchInput = document.querySelector("#course-search");
const courseCards = [...document.querySelectorAll(".course-card")];
const noResults = document.querySelector("#no-results");
let activeCategory = "all";

function filterCourses() {
    const query = searchInput.value.trim().toLowerCase();
    let visibleCount = 0;

    courseCards.forEach((card) => {
        const categoryMatches = activeCategory === "all" || card.dataset.category === activeCategory;
        const searchMatches = card.dataset.search.includes(query);
        const visible = categoryMatches && searchMatches;
        card.hidden = !visible;
        if (visible) visibleCount += 1;
    });

    noResults.hidden = visibleCount > 0;
    if (courseTrack) {
        courseTrack.scrollTo({ left: 0, behavior: "auto" });
        updateTrackButtons();
    }
}

filterButtons.forEach((button) => {
    button.addEventListener("click", () => {
        activeCategory = button.dataset.filter;
        filterButtons.forEach((item) => {
            const selected = item === button;
            item.classList.toggle("selected", selected);
            item.setAttribute("aria-pressed", String(selected));
        });
        filterCourses();
    });
});

if (searchInput) searchInput.addEventListener("input", filterCourses);

const videoDialog = document.querySelector("#video-dialog");
const videoFrame = document.querySelector("#course-video");
const videoTitle = document.querySelector("#video-dialog-title");

document.querySelectorAll(".video-button").forEach((button) => {
    button.addEventListener("click", () => {
        videoTitle.textContent = button.dataset.courseTitle;
        videoFrame.src = button.dataset.videoUrl;
        videoDialog.showModal();
    });
});

if (videoDialog) {
    document.querySelector(".video-dialog-close").addEventListener("click", () => videoDialog.close());
    videoDialog.addEventListener("close", () => videoFrame.removeAttribute("src"));
    videoDialog.addEventListener("click", (event) => {
        if (event.target === videoDialog) videoDialog.close();
    });
}

const menuToggle = document.querySelector(".menu-toggle");
const primaryNav = document.querySelector("#primary-nav");
if (menuToggle && primaryNav) {
    menuToggle.addEventListener("click", () => {
        const expanded = menuToggle.getAttribute("aria-expanded") === "true";
        menuToggle.setAttribute("aria-expanded", String(!expanded));
        primaryNav.classList.toggle("is-open", !expanded);
    });
    primaryNav.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", () => {
            primaryNav.classList.remove("is-open");
            menuToggle.setAttribute("aria-expanded", "false");
        });
    });
}

document.addEventListener("keydown", (event) => {
    if (event.key === "/" && !["INPUT", "TEXTAREA"].includes(document.activeElement.tagName)) {
        event.preventDefault();
        if (searchInput) searchInput.focus();
    }
});

const themeToggle = document.querySelector(".theme-toggle");
const themeLabel = document.querySelector(".theme-toggle-label");
const themeColor = document.querySelector('meta[name="theme-color"]');
const savedTheme = localStorage.getItem("cyber-tech-theme");
const systemPrefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;

function setTheme(theme, persist = false) {
    const isDark = theme === "dark";
    document.documentElement.dataset.theme = isDark ? "dark" : "light";
    if (themeToggle) {
        themeToggle.setAttribute("aria-pressed", String(isDark));
        themeToggle.setAttribute("aria-label", `Switch to ${isDark ? "light" : "dark"} mode`);
        themeLabel.textContent = isDark ? "Light mode" : "Dark mode";
    }
    if (themeColor) themeColor.content = isDark ? "#111827" : "#f7f9fc";
    if (persist) localStorage.setItem("cyber-tech-theme", theme);
}

setTheme(savedTheme || (systemPrefersDark ? "dark" : "light"));
if (themeToggle) {
    themeToggle.addEventListener("click", () => {
        const nextTheme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
        setTheme(nextTheme, true);
    });
}

const courseTrack = document.querySelector("#course-grid");
const trackButtons = document.querySelectorAll("[data-track-direction]");

function updateTrackButtons() {
    if (!courseTrack) return;
    const hasOverflow = courseTrack.scrollWidth > courseTrack.clientWidth + 2;
    trackButtons.forEach((button) => {
        const direction = Number(button.dataset.trackDirection);
        const atEdge = direction < 0
            ? courseTrack.scrollLeft <= 1
            : courseTrack.scrollLeft + courseTrack.clientWidth >= courseTrack.scrollWidth - 1;
        button.disabled = !hasOverflow || atEdge;
    });
    const controls = document.querySelector(".course-track-controls");
    if (controls) controls.hidden = !hasOverflow;
}

trackButtons.forEach((button) => {
    button.addEventListener("click", () => {
        courseTrack.scrollBy({
            left: Number(button.dataset.trackDirection) * courseTrack.clientWidth * 0.82,
            behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
        });
    });
});
if (courseTrack) {
    courseTrack.addEventListener("scroll", updateTrackButtons, { passive: true });
    window.addEventListener("resize", updateTrackButtons);
    window.addEventListener("load", updateTrackButtons, { once: true });
    updateTrackButtons();
}

const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
if ("IntersectionObserver" in window && !reducedMotion.matches) {
    const revealObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            entry.target.classList.toggle("is-visible", entry.isIntersecting);
        });
    }, { threshold: 0.06, rootMargin: "0px 0px -24px 0px" });

    document.querySelectorAll(
        "[data-reveal], .course-card, .my-course-row, .curriculum-module, .lesson-main > section",
    ).forEach((element, index) => {
        element.style.setProperty("--reveal-delay", `${Math.min(index % 4, 3) * 55}ms`);
        revealObserver.observe(element);
    });
    document.body.classList.add("reveal-enabled");
}

const parallaxVisual = document.querySelector(".hero-visual");
let parallaxFrame = 0;
if (parallaxVisual && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    const updateParallax = () => {
        parallaxFrame = 0;
        if (reducedMotion.matches) {
            parallaxVisual.style.removeProperty("--parallax-depth");
            return;
        }
        const bounds = parallaxVisual.getBoundingClientRect();
        const depth = Math.max(-12, Math.min(12, -(bounds.top / window.innerHeight) * 10));
        parallaxVisual.style.setProperty("--parallax-depth", `${depth.toFixed(2)}px`);
    };
    window.addEventListener("scroll", () => {
        if (!parallaxFrame) parallaxFrame = window.requestAnimationFrame(updateParallax);
    }, { passive: true });
    updateParallax();
    reducedMotion.addEventListener("change", updateParallax);
}

const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
const cursorDot = document.querySelector(".custom-cursor-dot");
const cursorRing = document.querySelector(".custom-cursor-ring");
if (finePointer.matches) {
    document.addEventListener("pointermove", (event) => {
        if (reducedMotion.matches) {
            document.body.classList.remove("custom-cursor-enabled");
            return;
        }
        cursorDot.style.transform = `translate3d(${event.clientX}px, ${event.clientY}px, 0)`;
        cursorRing.style.transform = `translate3d(${event.clientX}px, ${event.clientY}px, 0)`;
        document.body.classList.add("custom-cursor-enabled");
    }, { passive: true });

    document.addEventListener("pointerover", (event) => {
        if (!(event.target instanceof Element)) return;
        const target = event.target.closest("a, button, [role='button']");
        cursorRing.classList.toggle(
            "is-hovering",
            !reducedMotion.matches && document.body.classList.contains("custom-cursor-enabled") && Boolean(target),
        );
    });
    reducedMotion.addEventListener("change", (event) => {
        if (event.matches) {
            document.body.classList.remove("custom-cursor-enabled");
            cursorRing.classList.remove("is-hovering");
        }
    });
}

if (finePointer.matches) {
    document.querySelectorAll(".button, .track-button, .theme-toggle").forEach((button) => {
        button.addEventListener("pointermove", (event) => {
            if (reducedMotion.matches) {
                button.style.removeProperty("--magnetic-x");
                button.style.removeProperty("--magnetic-y");
                return;
            }
            const bounds = button.getBoundingClientRect();
            const offsetX = (event.clientX - bounds.left - bounds.width / 2) * 0.12;
            const offsetY = (event.clientY - bounds.top - bounds.height / 2) * 0.12;
            button.style.setProperty("--magnetic-x", `${Math.max(-4, Math.min(4, offsetX))}px`);
            button.style.setProperty("--magnetic-y", `${Math.max(-4, Math.min(4, offsetY))}px`);
        });
        button.addEventListener("pointerleave", () => {
            button.style.removeProperty("--magnetic-x");
            button.style.removeProperty("--magnetic-y");
        });
    });
    reducedMotion.addEventListener("change", (event) => {
        if (event.matches) {
            document.querySelectorAll(".button, .track-button, .theme-toggle").forEach((button) => {
                button.style.removeProperty("--magnetic-x");
                button.style.removeProperty("--magnetic-y");
            });
        }
    });
}
