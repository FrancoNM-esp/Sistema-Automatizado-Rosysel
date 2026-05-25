/* =====================================================
   ROSYSEL V.G. — THEME SWITCHER
   Aplica tema desde localStorage antes del primer paint.
   No toca formularios, rutas, ni lógica existente.
   ===================================================== */

(function () {
    'use strict';

    var STORAGE_KEY  = 'rosysel_theme';
    var DEFAULT      = 'rosysel';
    var VALID_THEMES = ['rosysel', 'cherry', 'lavender', 'sakura', 'choco'];

    /* ── 1. Leer y aplicar tema guardado (inmediatamente) ──── */
    function getSaved() {
        try { return localStorage.getItem(STORAGE_KEY) || DEFAULT; } catch (e) { return DEFAULT; }
    }

    function setTheme(theme) {
        if (VALID_THEMES.indexOf(theme) === -1) theme = DEFAULT;
        document.documentElement.setAttribute('data-theme', theme);
        try { localStorage.setItem(STORAGE_KEY, theme); } catch (e) {}
        refreshUI(theme);
    }

    function refreshUI(active) {
        VALID_THEMES.forEach(function (t) {
            var chk = document.getElementById('theme-check-' + t);
            if (chk) chk.classList.toggle('visible', t === active);
        });
    }

    /* Aplicar ANTES del DOMContentLoaded para evitar flash */
    var current = getSaved();
    document.documentElement.setAttribute('data-theme', current);

    /* ── 2. Conectar UI cuando el DOM esté listo ────────────── */
    document.addEventListener('DOMContentLoaded', function () {
        refreshUI(current);

        /* Botones de tema — atributo data-choose-theme */
        document.querySelectorAll('[data-choose-theme]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                setTheme(this.getAttribute('data-choose-theme'));
            });
        });
    });

})();
