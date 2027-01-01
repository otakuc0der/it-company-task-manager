document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("[data-password-toggle]").forEach(function (button) {
    const inputId = button.getAttribute("aria-controls");
    const input = document.getElementById(inputId);
    const icon = button.querySelector("i");

    if (!input || !icon) return;

    button.addEventListener("click", function () {
      const isHidden = input.type === "password";

      input.type = isHidden ? "text" : "password";

      icon.classList.toggle("bi-eye-fill", isHidden);
      icon.classList.toggle("bi-eye-slash-fill", !isHidden);

      button.setAttribute(
        "aria-label",
        isHidden ? button.dataset.hideLabel : button.dataset.showLabel
      );
    });
  });
});
