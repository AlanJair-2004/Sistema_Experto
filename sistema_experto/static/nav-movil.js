/**
 * Menú lateral móvil — drawer + overlay.
 * Garantiza que el menú esté CERRADO al cargar/restaurar la página y
 * que el botón ☰ siempre pueda abrirlo/cerrarlo.
 */
(function () {

    function $sidebar()  { return document.querySelector('.sidebar'); }
    function $overlay()  { return document.getElementById('sidebarOverlay'); }
    function $toggle()   { return document.getElementById('menuToggle'); }

    function setOpen(open) {
        var s = $sidebar(), o = $overlay();
        if (s) s.classList.toggle('active', open);
        if (o) o.classList.toggle('active', open);
        document.documentElement.classList.toggle('drawer-open', open);
    }

    function close() { setOpen(false); }

    function toggle() {
        var s = $sidebar();
        if (!s) return;
        setOpen(!s.classList.contains('active'));
    }

    /* 1) Si el navegador restauró clases activas en el HTML, las quitamos
          lo antes posible para evitar el "flash" del menú abierto. */
    function preClose() {
        var s = $sidebar(), o = $overlay();
        if (s) s.classList.remove('active');
        if (o) o.classList.remove('active');
        document.documentElement.classList.remove('drawer-open');
    }
    preClose();
    document.addEventListener('readystatechange', preClose, { once: false });

    function init() {
        close();

        var t = $toggle(), o = $overlay(), s = $sidebar();

        if (t) {
            t.addEventListener('click', function (e) {
                e.preventDefault();
                e.stopPropagation();
                toggle();
            });
        }
        if (o) o.addEventListener('click', close);

        if (s) {
            s.querySelectorAll('a[href]').forEach(function (a) {
                a.addEventListener('click', function () { close(); });
            });
        }

        document.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') close();
        });

        /* 2) BFCache / volver atrás. */
        window.addEventListener('pageshow', close);
        /* 3) Antes de salir de la página, cerramos para que la siguiente
              vista nunca herede el estado abierto al volver. */
        window.addEventListener('pagehide', close);
        window.addEventListener('beforeunload', close);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
