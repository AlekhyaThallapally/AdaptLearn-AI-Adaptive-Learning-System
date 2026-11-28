
document.addEventListener("DOMContentLoaded", function () {

    // Mobile sidebar toggle
    const menuButton = document.getElementById("menuButton");
    const sidebar = document.getElementById("sidebar");

    if (menuButton && sidebar) {
        menuButton.addEventListener("click", function () {
            sidebar.classList.toggle("open");
        });
    }
// Animate dashboard progress bars
const progressBars = document.querySelectorAll(".progress-fill");

progressBars.forEach(function (bar) {
    const score = Number(bar.dataset.score) || 0;

    bar.style.width = "0%";

    setTimeout(function () {
        bar.style.transition = "width 0.8s ease";
        bar.style.width = Math.min(100, Math.max(0, score)) + "%";
    }, 150);
});

});
