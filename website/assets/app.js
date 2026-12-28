const languageButton = document.querySelector("#lang-switch");
let currentLanguage = "vi";

function setLanguage(language) {
  currentLanguage = language;
  document.documentElement.lang = language;
  document.querySelectorAll("[data-vi][data-en]").forEach((element) => {
    element.innerHTML = element.dataset[language];
  });
  languageButton.textContent = language === "vi" ? "EN" : "VI";
  languageButton.setAttribute("aria-label", language === "vi" ? "Switch to English" : "Chuyển sang tiếng Việt");
}

languageButton?.addEventListener("click", () => {
  setLanguage(currentLanguage === "vi" ? "en" : "vi");
});

document.querySelector("#year").textContent = new Date().getFullYear();