/* ==========================================================================
   HeatAgent — shared top navigation
   Include on every phase page:
       <script src="common/nav.js" defer></script>
   It injects the nav bar as the first element of <body> and marks the link
   matching the current file as the active page.

   ADDING A PHASE: append one entry to PHASES below and nothing else changes.
   Set `ready: false` for a phase whose page does not exist yet — it renders
   greyed out and unclickable rather than 404-ing.
   ========================================================================== */
(function () {
  "use strict";

  var PHASES = [
    { file: "index.html",           label: "Overview",           ready: true },
    { file: "phase1_dataset.html",  label: "Phase 1 · Dataset",  ready: true },
    { file: "phase2_features.html", label: "Phase 2 · Features", ready: true },
    { file: "phase3_model.html",    label: "Phase 3 · Model",    ready: true },
    { file: "phase4_comparison.html", label: "Phase 4 · Comparison", ready: true },
    { file: "phase5_recommendations.html", label: "Phase 5 · Recommend", ready: true },
    { file: "phase6_impact.html",    label: "Phase 6 · Impact",    ready: true },
    { file: "phase7_agentic.html",   label: "Phase 7 · Agent",     ready: true },
    { file: "phase8_ablation.html",  label: "Phase 8 · Ablation",  ready: true },
    { file: "phase9_comparison.html", label: "Phase 9 · Strategies", ready: true }
  ];

  // Basename of the page being viewed; a bare directory URL means index.html.
  var current = location.pathname.split("/").pop() || "index.html";

  var nav = document.createElement("nav");
  nav.className = "ha-nav";

  var links = PHASES.map(function (p) {
    var active = p.file === current;
    return '<a href="' + p.file + '"' +
      (active ? ' aria-current="page"' : "") +
      (p.ready ? "" : ' class="ha-upcoming" title="Not built yet"') +
      ">" + p.label + "</a>";
  }).join("");

  nav.innerHTML =
    '<div class="ha-nav-inner">' +
      '<a class="ha-brand" href="index.html">Heat<span>Agent</span></a>' +
      '<div class="ha-links">' + links + "</div>" +
    "</div>";

  document.body.insertBefore(nav, document.body.firstChild);
})();
