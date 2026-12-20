document.addEventListener("click", (event) => {
  const languageLink = event.target.closest("a[data-lang]");
  if (languageLink) {
    try {
      localStorage.setItem("projomia-lang", languageLink.dataset.lang);
    } catch {
      // The language link still works when browser storage is unavailable.
    }
  }
});
