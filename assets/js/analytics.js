// Google Analytics 4. Paste the Measurement ID (looks like G-XXXXXXXXXX) between the quotes to switch it on.
// Analytics only runs after a visitor clicks "Accept" in the cookie banner.
window.GA_ID = "";
window.dataLayer = window.dataLayer || [];
function gtag() { dataLayer.push(arguments); }
(function () {
  var c = null; try { c = localStorage.getItem("msm_consent"); } catch (e) {}
  gtag("consent", "default", { analytics_storage: c === "granted" ? "granted" : "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", wait_for_update: 500 });
  if (window.GA_ID) {
    var s = document.createElement("script"); s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=" + window.GA_ID; document.head.appendChild(s);
    gtag("js", new Date()); gtag("config", window.GA_ID);
  }
})();
