(function () {
    "use strict";

    var THEME_KEY = "td-theme";

    /* 1. Sticky header scrolled glass separation */
    var siteHeader = document.getElementById("site-header");
    function syncHeaderScroll() {
        if (!siteHeader) return;
        siteHeader.classList.toggle("is-scrolled", window.scrollY > 10);
    }
    syncHeaderScroll();
    window.addEventListener("scroll", syncHeaderScroll, { passive: true });

    /* 2. Light / Dark theme toggle */
    var themeToggle = document.getElementById("theme-toggle");
    function getCurrentTheme() {
        var attr = document.documentElement.getAttribute("data-theme");
        if (attr === "dark" || attr === "light") return attr;
        return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
            ? "dark"
            : "light";
    }

    function applyTheme(theme, persist) {
        document.documentElement.setAttribute("data-theme", theme);
        if (persist) {
            try {
                localStorage.setItem(THEME_KEY, theme);
            } catch (e) {}
        }
        if (themeToggle) {
            var isDark = theme === "dark";
            themeToggle.setAttribute("aria-pressed", String(isDark));
            var label = themeToggle.querySelector(".theme-toggle-label");
            var icon = themeToggle.querySelector(".theme-toggle-icon");
            if (label) label.textContent = isDark ? "浅色" : "深色";
            if (icon) icon.textContent = isDark ? "☀" : "☾";
        }
    }

    applyTheme(getCurrentTheme(), false);
    if (themeToggle) {
        themeToggle.addEventListener("click", function () {
            var next = getCurrentTheme() === "dark" ? "light" : "dark";
            applyTheme(next, true);
        });
    }

    /* 3. Normalize active nav highlighting for decoded Chinese child routes */
    function normalizePath(p) {
        try {
            var decoded = decodeURIComponent(p || "/");
            return decoded.endsWith("/") ? decoded : decoded + "/";
        } catch (e) {
            return p || "/";
        }
    }
    var currentPath = normalizePath(window.location.pathname);
    document.querySelectorAll("[data-nav-href]").forEach(function (link) {
        if (link.getAttribute("aria-current") === "page") return;
        var targetPath = normalizePath(link.getAttribute("data-nav-href"));
        if (targetPath === "/" && currentPath === "/") {
            link.setAttribute("aria-current", "page");
        } else if (targetPath !== "/" && (currentPath === targetPath || currentPath.indexOf(targetPath) === 0)) {
            link.setAttribute("aria-current", "page");
        }
    });

    /* Decode percent-encoded Chinese URLs in search result metadata */
    document.querySelectorAll("[data-decode-path]").forEach(function (el) {
        try {
            el.textContent = decodeURIComponent(el.textContent || "");
        } catch (e) {}
    });

    /* 4. Mobile drawer navigation */
    var menuToggle = document.getElementById("menu-toggle");
    var drawer = document.getElementById("mobile-drawer");
    var drawerBackdrop = document.getElementById("mobile-drawer-backdrop");
    var drawerClose = document.getElementById("drawer-close");

    function openDrawer() {
        if (!drawer || !drawerBackdrop) return;
        drawerBackdrop.hidden = false;
        requestAnimationFrame(function () {
            drawerBackdrop.classList.add("is-open");
            drawer.classList.add("is-open");
        });
        drawer.setAttribute("aria-hidden", "false");
        if (menuToggle) menuToggle.setAttribute("aria-expanded", "true");
        document.body.style.overflow = "hidden";
        if (drawerClose) drawerClose.focus();
    }

    function closeDrawer() {
        if (!drawer || !drawerBackdrop) return;
        drawerBackdrop.classList.remove("is-open");
        drawer.classList.remove("is-open");
        drawer.setAttribute("aria-hidden", "true");
        if (menuToggle) menuToggle.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
        window.setTimeout(function () {
            if (!drawer.classList.contains("is-open")) {
                drawerBackdrop.hidden = true;
            }
        }, 220);
        if (menuToggle) menuToggle.focus();
    }

    if (menuToggle) menuToggle.addEventListener("click", openDrawer);
    if (drawerClose) drawerClose.addEventListener("click", closeDrawer);
    if (drawerBackdrop) drawerBackdrop.addEventListener("click", closeDrawer);

    /* 5. Gallery & StreamField Lightbox */
    var lightbox = document.getElementById("atelier-lightbox");
    var lbImg = document.getElementById("lightbox-image");
    var lbCaption = document.getElementById("lightbox-caption");
    var lbCounter = document.getElementById("lightbox-counter");
    var lbClose = document.getElementById("lightbox-close");
    var lbPrev = document.getElementById("lightbox-prev");
    var lbNext = document.getElementById("lightbox-next");

    var lbItems = [];
    var lbIndex = 0;
    var lbLastFocus = null;

    function renderLightboxItem() {
        if (!lbItems.length || !lbImg) return;
        var item = lbItems[lbIndex];
        lbImg.src = item.src;
        lbImg.alt = item.caption || "";
        if (lbCaption) lbCaption.textContent = item.caption || "";
        if (lbCounter) lbCounter.textContent = (lbIndex + 1) + " / " + lbItems.length;
        var multi = lbItems.length > 1;
        if (lbPrev) lbPrev.hidden = !multi;
        if (lbNext) lbNext.hidden = !multi;
    }

    function openLightbox(items, index, triggerEl) {
        if (!lightbox || !items.length) return;
        lbItems = items;
        lbIndex = index;
        lbLastFocus = triggerEl || document.activeElement;
        renderLightboxItem();
        lightbox.classList.add("is-open");
        lightbox.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
        if (lbClose) lbClose.focus();
    }

    function closeLightbox() {
        if (!lightbox || !lightbox.classList.contains("is-open")) return;
        lightbox.classList.remove("is-open");
        lightbox.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
        if (lbLastFocus && typeof lbLastFocus.focus === "function") {
            lbLastFocus.focus();
        }
    }

    function stepLightbox(delta) {
        if (lbItems.length < 2) return;
        lbIndex = (lbIndex + delta + lbItems.length) % lbItems.length;
        renderLightboxItem();
    }

    document.querySelectorAll("[data-lightbox-src]").forEach(function (trigger) {
        trigger.addEventListener("click", function () {
            var group = trigger.getAttribute("data-lightbox-group") || "default";
            var groupTriggers = Array.prototype.slice.call(
                document.querySelectorAll('[data-lightbox-group="' + group + '"][data-lightbox-src]')
            );
            var items = groupTriggers.map(function (el) {
                return {
                    src: el.getAttribute("data-lightbox-src"),
                    caption: el.getAttribute("data-lightbox-caption") || ""
                };
            });
            var idx = Math.max(0, groupTriggers.indexOf(trigger));
            openLightbox(items, idx, trigger);
        });
    });

    if (lbClose) lbClose.addEventListener("click", closeLightbox);
    if (lbPrev) lbPrev.addEventListener("click", function () { stepLightbox(-1); });
    if (lbNext) lbNext.addEventListener("click", function () { stepLightbox(1); });
    if (lightbox) {
        lightbox.addEventListener("click", function (event) {
            if (event.target === lightbox) closeLightbox();
        });
    }

    document.addEventListener("keydown", function (event) {
        if (lightbox && lightbox.classList.contains("is-open")) {
            if (event.key === "Escape") closeLightbox();
            else if (event.key === "ArrowLeft") stepLightbox(-1);
            else if (event.key === "ArrowRight") stepLightbox(1);
            return;
        }
        if (drawer && drawer.classList.contains("is-open") && event.key === "Escape") {
            closeDrawer();
        }
    });

    /* 6. Progressive client-side validation feedback for FormPage */
    document.querySelectorAll("form[data-validate-form]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            var firstInvalid = null;
            form.querySelectorAll(".client-field-error").forEach(function (n) { n.remove(); });
            form.querySelectorAll("input[required], textarea[required], select[required]").forEach(function (field) {
                var empty = !String(field.value || "").trim();
                field.setAttribute("aria-invalid", empty ? "true" : "false");
                if (empty) {
                    if (!firstInvalid) firstInvalid = field;
                    var msg = document.createElement("p");
                    msg.className = "client-field-error";
                    msg.setAttribute("role", "alert");
                    msg.textContent = "请填写此必填项。";
                    field.insertAdjacentElement("afterend", msg);
                }
            });
            if (firstInvalid) {
                event.preventDefault();
                firstInvalid.focus();
            }
        });
    });
})();
