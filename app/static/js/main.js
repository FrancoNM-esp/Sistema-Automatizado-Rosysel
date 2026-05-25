document.addEventListener("DOMContentLoaded", function () {
    console.log("Rosysel V.G. cargado correctamente");

    /* ── Resaltar navlink activo según URL actual ── */
    var currentPath = window.location.pathname;
    document.querySelectorAll(".navbar .nav-link").forEach(function (link) {
        var href = link.getAttribute("href");
        if (href && href !== "/" && currentPath.startsWith(href)) {
            link.classList.add("nav-link-active");
        } else if (href === "/" && currentPath === "/") {
            link.classList.add("nav-link-active");
        }
    });
});
