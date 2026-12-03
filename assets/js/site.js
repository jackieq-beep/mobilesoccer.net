window.dataLayer = window.dataLayer || [];
window.gtag = window.gtag || function () { dataLayer.push(arguments); };
(function () {
  // Cookie choice
  var box = document.querySelector("[data-cookies]");
  var get = function () { try { return localStorage.getItem("msm_consent"); } catch (e) { return null; } };
  var set = function (v) {
    try { localStorage.setItem("msm_consent", v); } catch (e) {}
    gtag("consent", "update", { analytics_storage: v });
    if (v === "denied") document.cookie.split(";").forEach(function (c) { var n = c.split("=")[0].trim(); if (/^_ga/.test(n)) document.cookie = n + "=; Max-Age=0; path=/; domain=." + location.hostname.replace(/^www\./, ""); });
    box.hidden = true;
  };
  if (box) {
    box.querySelectorAll("[data-consent]").forEach(function (b) { b.addEventListener("click", function () { set(b.dataset.consent); }); });
    document.querySelectorAll("[data-cookie-settings]").forEach(function (b) { b.addEventListener("click", function (e) { e.preventDefault(); box.hidden = false; }); });
    if (window.GA_ID && !get()) box.hidden = false;
  }
  // Count clicks on the email address as leads
  document.querySelectorAll('a[href^="mailto:"]').forEach(function (a) { a.addEventListener("click", function () { gtag("event", "generate_lead", { method: "email" }); }); });
})();
