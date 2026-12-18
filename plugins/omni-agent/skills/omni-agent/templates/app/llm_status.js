// Page-load LLM status (copy to <project>/app/static/llm_status.js and add
//   <span id="llm-status" aria-live="polite"></span>
//   <script src="/static/llm_status.js" defer></script>
// to the page). On every load it asks the server which provider and model will answer next. The server
// clears expired cooldowns and refreshes stale model lists on that call, so after a provider's limit resets
// (for example at 00:00 UTC) the first option in the priority list is chosen again automatically.
(function () {
  var STATUS_URL = window.LLM_STATUS_URL || "/api/llm/status";

  function localTime(iso) {
    if (!iso) return "";
    var d = new Date(iso);
    return d.toLocaleString([], { hour: "2-digit", minute: "2-digit", day: "numeric", month: "short" });
  }

  function render(st) {
    var el = document.getElementById("llm-status");
    if (!el) return;
    if (st.active) {
      var fallback = st.active.priority > 1 ? " (fallback)" : "";
      el.textContent = "AI: " + st.active.provider + " \u00b7 " + st.active.model + fallback;
      el.title = st.next_reset ? "Higher-priority option back at " + localTime(st.next_reset) : "";
      el.dataset.state = st.active.priority > 1 ? "fallback" : "primary";
    } else {
      el.textContent = st.next_reset
        ? "AI providers are at their limits until " + localTime(st.next_reset)
        : "No AI provider is configured";
      el.dataset.state = "down";
    }
    window.dispatchEvent(new CustomEvent("llm-status", { detail: st }));
  }

  function load() {
    fetch(STATUS_URL, { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
      .then(render)
      .catch(function () {
        var el = document.getElementById("llm-status");
        if (el) { el.textContent = "AI status unavailable"; el.dataset.state = "unknown"; }
      });
  }

  // On every page load, and again when the tab becomes visible after being in the background.
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", load);
  else load();
  document.addEventListener("visibilitychange", function () { if (!document.hidden) load(); });
  window.refreshLlmStatus = load;
})();
