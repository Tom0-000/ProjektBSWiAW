// Potwierdzenie usuwania bez inline JS (zgodne z restrykcyjnym CSP, R-04).
document.addEventListener("submit", (event) => {
  const message = event.target.dataset.confirm;
  if (message && !window.confirm(message)) {
    event.preventDefault();
  }
});
