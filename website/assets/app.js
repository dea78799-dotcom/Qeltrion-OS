const root = document.documentElement;
const header = document.querySelector("#site-header");
const languageButton = document.querySelector("#language-toggle");
const themeButton = document.querySelector("#theme-toggle");
const menuButton = document.querySelector("#menu-toggle");
const siteNav = document.querySelector("#site-nav");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

let currentLanguage = "vi";
let scrollQueued = false;

function readStorage(key) {
  try {
    return window.localStorage.getItem(key);
  } catch (_) {
    return null;
  }
}

function writeStorage(key, value) {
  try {
    window.localStorage.setItem(key, value);
  } catch (_) {
    // The site remains fully usable when storage is unavailable.
  }
}

function updateThemeLabel(theme) {
  if (!themeButton) return;
  const isLight = theme === "light";
  themeButton.setAttribute("aria-pressed", String(isLight));
  themeButton.setAttribute(
    "aria-label",
    currentLanguage === "vi"
      ? (isLight ? "Chuyển sang chế độ tối" : "Chuyển sang chế độ sáng")
      : (isLight ? "Switch to dark mode" : "Switch to light mode")
  );
}

function setTheme(theme, persist = true) {
  const nextTheme = theme === "light" ? "light" : "dark";
  root.dataset.theme = nextTheme;
  updateThemeLabel(nextTheme);
  if (persist) writeStorage("qeltrion-theme", nextTheme);
}

function updateMenuLabel(isOpen) {
  if (!menuButton) return;
  const labels = currentLanguage === "vi"
    ? { open: "Đóng menu điều hướng", closed: "Mở menu điều hướng" }
    : { open: "Close navigation menu", closed: "Open navigation menu" };
  menuButton.setAttribute("aria-label", isOpen ? labels.open : labels.closed);
}

function setMenuOpen(isOpen) {
  if (!menuButton || !siteNav) return;
  siteNav.classList.toggle("is-open", isOpen);
  menuButton.setAttribute("aria-expanded", String(isOpen));
  updateMenuLabel(isOpen);
}

function setLanguage(language, persist = true) {
  currentLanguage = language === "en" ? "en" : "vi";
  root.lang = currentLanguage;

  document.querySelectorAll("[data-vi][data-en]").forEach((element) => {
    const translated = element.getAttribute(`data-${currentLanguage}`);
    if (translated !== null) element.innerHTML = translated;
  });

  document.title = currentLanguage === "vi"
    ? "Qeltrion OS — Hệ điều hành thử nghiệm"
    : "Qeltrion OS — Build with evidence";

  if (languageButton) {
    languageButton.textContent = currentLanguage === "vi" ? "EN" : "VI";
    languageButton.setAttribute(
      "aria-label",
      currentLanguage === "vi" ? "Switch to English" : "Chuyển sang tiếng Việt"
    );
  }

  if (siteNav) {
    siteNav.setAttribute(
      "aria-label",
      currentLanguage === "vi" ? "Điều hướng chính" : "Main navigation"
    );
  }

  updateThemeLabel(root.dataset.theme);
  updateMenuLabel(siteNav?.classList.contains("is-open") ?? false);
  if (persist) writeStorage("qeltrion-language", currentLanguage);
}

languageButton?.addEventListener("click", () => {
  setLanguage(currentLanguage === "vi" ? "en" : "vi");
});

themeButton?.addEventListener("click", () => {
  setTheme(root.dataset.theme === "dark" ? "light" : "dark");
});

menuButton?.addEventListener("click", () => {
  setMenuOpen(!siteNav?.classList.contains("is-open"));
});

siteNav?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => setMenuOpen(false));
});

document.addEventListener("click", (event) => {
  if (
    siteNav?.classList.contains("is-open") &&
    !siteNav.contains(event.target) &&
    !menuButton?.contains(event.target)
  ) {
    setMenuOpen(false);
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && siteNav?.classList.contains("is-open")) {
    setMenuOpen(false);
    menuButton?.focus();
  }
});

window.addEventListener("resize", () => {
  if (window.innerWidth > 760) setMenuOpen(false);
});

function updateHeader() {
  header?.classList.toggle("is-scrolled", window.scrollY > 12);
  scrollQueued = false;
}

window.addEventListener("scroll", () => {
  if (scrollQueued) return;
  scrollQueued = true;
  window.requestAnimationFrame(updateHeader);
}, { passive: true });
updateHeader();

if (!reducedMotion.matches && "IntersectionObserver" in window) {
  root.classList.add("motion-ready");
  const revealObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("is-visible");
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -35px 0px" });

  document.querySelectorAll("[data-reveal]").forEach((element) => {
    revealObserver.observe(element);
  });
}

const savedLanguage = readStorage("qeltrion-language");
if (savedLanguage === "en" || savedLanguage === "vi") {
  setLanguage(savedLanguage, false);
} else {
  updateMenuLabel(false);
  updateThemeLabel(root.dataset.theme);
}

const currentTheme = readStorage("qeltrion-theme");
if (currentTheme === "light" || currentTheme === "dark") {
  setTheme(currentTheme, false);
}

const yearElement = document.querySelector("#year");
if (yearElement) yearElement.textContent = String(new Date().getFullYear());
