/* Portfolio interactions: theme toggle, reveal on scroll, form UX. No dependencies. */
(function () {
  "use strict";

  // Theme toggle (preference stored per browser; page works without storage).
  var toggle = document.getElementById("theme-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var root = document.documentElement;
      var next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-bs-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
    });
  }

  // Reveal on scroll (skipped when the visitor prefers reduced motion).
  var items = document.querySelectorAll(".reveal");
  var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!("IntersectionObserver" in window) || reduced) {
    items.forEach(function (el) { el.classList.add("is-visible"); });
  } else {
    document.documentElement.classList.add("js-reveal");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: "0px 0px -40px 0px" });
    items.forEach(function (el) { io.observe(el); });
  }

  // Contact form: disable the button while sending, and jump to the form after an error.
  var form = document.querySelector(".contact-form");
  if (form) {
    form.addEventListener("submit", function () {
      var button = form.querySelector("button[type=submit]");
      if (button && form.checkValidity()) {
        button.disabled = true;
        button.textContent = button.getAttribute("data-sending") || "…";
      }
    });
    if (form.querySelector(".is-invalid")) {
      var section = document.getElementById("contact");
      if (section) { section.scrollIntoView(); }
    }
  }

  // Highlight the nav link of the section currently in view.
  var links = document.querySelectorAll(".navbar .nav-link[href*='#']");
  var map = {};
  links.forEach(function (link) {
    var id = link.getAttribute("href").split("#")[1];
    var target = id && document.getElementById(id);
    if (target) { map[id] = link; }
  });
  if ("IntersectionObserver" in window && Object.keys(map).length) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          links.forEach(function (l) { l.classList.remove("active"); });
          var link = map[entry.target.id];
          if (link) { link.classList.add("active"); }
        }
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    Object.keys(map).forEach(function (id) { spy.observe(document.getElementById(id)); });
  }
})();
