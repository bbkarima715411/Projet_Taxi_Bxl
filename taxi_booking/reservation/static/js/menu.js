document.addEventListener("DOMContentLoaded", function () {
    const menuToggle = document.querySelector(".menu-toggle");
    const navLinks = document.querySelector(".nav-links");

    if (menuToggle && navLinks) {
        menuToggle.addEventListener("click", function () {
            navLinks.classList.toggle("show");
            console.log("✅ Menu toggle cliqué !");
        });
    } else {
        console.error("❌ Erreur : .menu-toggle ou .nav-links introuvable !");
    }
});



