function setCookie(name, value, days = 365) {
  const maxAge = days * 24 * 60 * 60;

  document.cookie = `${name}=${encodeURIComponent(value)}; path=/; max-age=${maxAge}; SameSite=Lax`;
}

function getCookie(name) {
  const cookie = document.cookie
    .split("; ")
    .find(item => item.startsWith(`${name}=`));

  return cookie ? decodeURIComponent(cookie.substring(name.length + 1)) : null;
}

function initThemeSwitcher() {
  const themeButtons = document.querySelectorAll(".theme-option");
  const savedTheme = getCookie("theme") || "light";

  function applyTheme(theme) {
    document.body.classList.toggle("theme-dark", theme === "dark");

    themeButtons.forEach(button => {
      const isActive = button.dataset.theme === theme;

      button.classList.toggle("active", isActive);
      button.setAttribute("aria-pressed", String(isActive));
    });
  }

  applyTheme(savedTheme);

  themeButtons.forEach(button => {
    button.addEventListener("click", () => {
      const theme = button.dataset.theme;

      setCookie("theme", theme);
      applyTheme(theme);
    });
  });
}

function initSidebar() {
  const sidebarToggle = document.getElementById("sidebarToggle");
  const sidebarClose = document.getElementById("sidebarClose");
  const sidebarBackdrop = document.getElementById("sidebarBackdrop");

  function closeSidebar() {
    document.body.classList.remove("sidebar-open");
    sidebarToggle?.setAttribute("aria-expanded", "false");
  }

  sidebarToggle?.addEventListener("click", () => {
    const isOpen = document.body.classList.toggle("sidebar-open");

    sidebarToggle.setAttribute("aria-expanded", String(isOpen));
  });

  sidebarClose?.addEventListener("click", closeSidebar);
  sidebarBackdrop?.addEventListener("click", closeSidebar);

  document.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      closeSidebar();
    }
  });
}

function initMessages() {
  document.querySelectorAll("[data-app-message]").forEach(message => {
    const closeButton = message.querySelector("[data-app-message-close]");

    const timer = setTimeout(() => {
      message.remove();
    }, 4500);

    closeButton?.addEventListener("click", () => {
      clearTimeout(timer);
      message.remove();
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initThemeSwitcher();
  initSidebar();
  initMessages();
});
