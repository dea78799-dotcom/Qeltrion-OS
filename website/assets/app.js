const languageButton = document.querySelector("#lang-switch");
const menuButton = document.querySelector("#menu-toggle");
const siteNav = document.querySelector("#site-nav");
let currentLanguage = "vi";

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

function setLanguage(language) {
  currentLanguage = language;
  document.documentElement.lang = language;
  document.querySelectorAll("[data-vi][data-en]").forEach((element) => {
    element.innerHTML = element.dataset[language];
  });
  languageButton.textContent = language === "vi" ? "EN" : "VI";
  languageButton.setAttribute("aria-label", language === "vi" ? "Switch to English" : "Chuyển sang tiếng Việt");
  siteNav?.setAttribute("aria-label", language === "vi" ? "Điều hướng chính" : "Main navigation");
  updateMenuLabel(siteNav?.classList.contains("is-open") ?? false);
}

languageButton?.addEventListener("click", () => {
  setLanguage(currentLanguage === "vi" ? "en" : "vi");
});

menuButton?.addEventListener("click", () => {
  setMenuOpen(!siteNav?.classList.contains("is-open"));
});

siteNav?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => setMenuOpen(false));
});

document.addEventListener("click", (event) => {
  if (siteNav?.classList.contains("is-open") &&
      !siteNav.contains(event.target) &&
      !menuButton?.contains(event.target)) {
    setMenuOpen(false);
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && siteNav?.classList.contains("is-open")) {
    setMenuOpen(false);
    menuButton?.focus();
  }
});

updateMenuLabel(false);
document.querySelector("#year").textContent = new Date().getFullYear();
