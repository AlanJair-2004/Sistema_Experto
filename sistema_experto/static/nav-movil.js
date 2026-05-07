/**
 * Menú lateral — drawer móvil + colapso de escritorio.
 *
 *   • En MÓVIL (≤ 992 px): el botón ☰ abre/cierra la sidebar como drawer
 *     con overlay. Siempre se cierra al cargar/restaurar la página y al
 *     navegar a un link interno.
 *
 *   • En ESCRITORIO (> 992 px): el botón ☰ oculta/muestra la sidebar.
 *     El estado se persiste en localStorage, así que al cambiar de página
 *     el usuario sigue viendo la sidebar plegada o desplegada según haya
 *     elegido.
 */
(function () {

    var DESKTOP_MQ = '(min-width: 993px)';
    var STORAGE_KEY = 'sd:sidebarHidden';

    function $sidebar() { return document.querySelector('.sidebar'); }
    function $overlay() { return document.getElementById('sidebarOverlay'); }
    function $toggle()  { return document.getElementById('menuToggle'); }
    function isDesktop() { return window.matchMedia(DESKTOP_MQ).matches; }

    /* ---------- Estado escritorio (oculta / muestra) ---------- */
    function readDesktopState() {
        try { return localStorage.getItem(STORAGE_KEY) === '1'; }
        catch (e) { return false; }
    }
    function writeDesktopState(hidden) {
        try { localStorage.setItem(STORAGE_KEY, hidden ? '1' : '0'); }
        catch (e) { /* sin storage: estado solo válido en esta página */ }
    }
    function applyDesktopState(hidden) {
        document.documentElement.classList.toggle('sidebar-hidden', hidden);
        var t = $toggle();
        if (t) {
            t.setAttribute('aria-expanded', hidden ? 'false' : 'true');
            t.setAttribute('aria-label', hidden ? 'Mostrar menú' : 'Ocultar menú');
        }
    }
    function toggleDesktop() {
        var hidden = !document.documentElement.classList.contains('sidebar-hidden');
        applyDesktopState(hidden);
        writeDesktopState(hidden);
    }

    /* ---------- Estado móvil (drawer) ---------- */
    function setMobileOpen(open) {
        var s = $sidebar(), o = $overlay();
        if (s) s.classList.toggle('active', open);
        if (o) o.classList.toggle('active', open);
        document.documentElement.classList.toggle('drawer-open', open);
    }
    function closeMobile() { setMobileOpen(false); }
    function toggleMobile() {
        var s = $sidebar();
        if (!s) return;
        setMobileOpen(!s.classList.contains('active'));
    }

    /* ---------- Toggle unificado ---------- */
    function handleToggle(e) {
        if (e) { e.preventDefault(); e.stopPropagation(); }
        if (isDesktop()) toggleDesktop();
        else             toggleMobile();
    }

    /* ---------- Limpieza temprana (evita flash del drawer abierto) ---------- */
    function preClose() {
        var s = $sidebar(), o = $overlay();
        if (s) s.classList.remove('active');
        if (o) o.classList.remove('active');
        document.documentElement.classList.remove('drawer-open');
    }

    /* Sincroniza la clase de escritorio según viewport */
    function syncOnResize() {
        if (isDesktop()) {
            applyDesktopState(readDesktopState());
        } else {
            // En móvil, la clase de escritorio no aplica; se limpia para evitar
            // que reglas heredadas trasladen la sidebar dos veces.
            document.documentElement.classList.remove('sidebar-hidden');
        }
    }

    preClose();
    syncOnResize();
    document.addEventListener('readystatechange', preClose, { once: false });

    function init() {
        closeMobile();
        syncOnResize();

        var t = $toggle(), o = $overlay(), s = $sidebar();

        if (t) t.addEventListener('click', handleToggle);
        if (o) o.addEventListener('click', closeMobile);

        if (s) {
            s.querySelectorAll('a[href]').forEach(function (a) {
                a.addEventListener('click', function () {
                    if (!isDesktop()) closeMobile();
                });
            });
        }

        document.addEventListener('keydown', function (e) {
            if (e.key === 'Escape' && !isDesktop()) closeMobile();
        });

        /* BFCache / volver atrás: re-aplica estado correcto */
        window.addEventListener('pageshow',     syncOnResize);
        window.addEventListener('pagehide',     closeMobile);
        window.addEventListener('beforeunload', closeMobile);

        /* Resize: ajusta entre móvil y escritorio */
        var rTimer;
        window.addEventListener('resize', function () {
            clearTimeout(rTimer);
            rTimer = setTimeout(syncOnResize, 100);
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
