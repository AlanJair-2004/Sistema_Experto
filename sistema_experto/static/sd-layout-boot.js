/**
 * Establece data-sd-layout en <html> antes del CSS (sin defer).
 * Debe usar la misma lógica que nav-movil.js (sidebar + ~52% del ancho, 300–620px).
 */
(function () {
    var iw = window.innerWidth || (document.documentElement && document.documentElement.clientWidth) || 0;
    var vv = window.visualViewport;
    if (vv && typeof vv.width === 'number' && vv.width > 0) {
        iw = Math.min(iw, vv.width);
    }
    var sw = 264;
    try {
        var st = getComputedStyle(document.documentElement);
        var parsed = parseFloat(st.getPropertyValue('--md-sidebar-w').trim());
        if (parsed > 0) sw = parsed;
    } catch (e) {}
    var minMain = Math.max(300, Math.min(620, Math.round(iw * 0.52)));
    document.documentElement.setAttribute('data-sd-layout', iw < sw + minMain ? 'compact' : 'wide');
})();
