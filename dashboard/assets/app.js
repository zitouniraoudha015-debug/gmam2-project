(function () {
  "use strict";
  var D = window.KPI_DATA, Y = D.years, EX = D.extras, draws = [];
  var tip = document.getElementById("tip");
  var fmt = function (v, d) { return v == null ? "–" : Number(v).toLocaleString("en-US", {minimumFractionDigits: d, maximumFractionDigits: d}); };
  var esc = function (s) { return String(s).replace(/[&<>]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c]; }); };
  var showTip = function (e, h) { tip.innerHTML = h; tip.style.display = "block";
    var L = e.clientX + 14, T = e.clientY - tip.offsetHeight - 10; if (L + tip.offsetWidth > innerWidth - 8) L = e.clientX - tip.offsetWidth - 14; if (T < 8) T = e.clientY + 14;
    tip.style.left = L + "px"; tip.style.top = T + "px"; };
  var hideTip = function () { tip.style.display = "none"; };
  var bind = function (host, sel, fn) { host.querySelectorAll(sel).forEach(function (el) { el.addEventListener("pointermove", function (e) { showTip(e, fn(el)); }); el.addEventListener("pointerleave", hideTip); }); };

  /* ---------- shared helpers ---------- */
  function status(k, change) {
    if (change == null || Math.abs(change) < (k.unit === "%" ? 0.5 : 1)) return ["flat", "≈ unchanged"];
    var good = (k.better === "up") === (change > 0);
    return [good ? "good" : "bad", good ? "improving" : "worsening"];
  }
  function chip(label, k, change) {
    var s = status(k, change), arrow = change > 0 ? "▲" : change < 0 ? "▼" : "", sign = change > 0 ? "+" : change < 0 ? "−" : "";
    return '<span class="' + s[0] + '">' + label + " <b>" + arrow + " " + sign + fmt(Math.abs(change), Math.abs(change) < 10 ? 1 : 0) + " " + k.change_unit + "</b> · " + s[1] + "</span>";
  }
  function ticks(lo, hi, n) {
    var raw = (hi - lo) / n, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p, st = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * p, t = [];
    for (var v = Math.floor(lo / st + 1e-9) * st; v <= Math.ceil(hi / st - 1e-9) * st + st * .01; v += st) t.push(+v.toFixed(8));
    return t;
  }
  var T = function (x, y, s, o) { o = o || {}; return '<text x="' + x + '" y="' + y + '" text-anchor="' + (o.a || "middle") + '" font-size="' + (o.s || 11) + '" fill="' + (o.c || "var(--ink3)") + '"' + (o.m === false ? "" : ' font-family="var(--mono)"') + (o.w ? ' font-weight="' + o.w + '"' : "") + ">" + s + "</text>"; };
  var yAxis = function (m, W, ih, tk, lo, hi, suffix) { return tk.map(function (v) { var y = m.t + ih - (v - lo) / (hi - lo) * ih;
    return '<line x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + y + '" y2="' + y + '" stroke="' + (v === 0 && lo < 0 ? "var(--ink3)" : "var(--grid)") + '"/>' + T(m.l - 6, y + 4, fmt(v, 0) + (suffix || ""), {a: "end"}); }).join(""); };
  var xYears = function (m, iw, H, n, x, step) { return Y.map(function (yr, i) { return yr % (step || 5) === 0 ? T(x(i), H - 6, yr) : ""; }).join(""); };
  var legend = function (items) { return '<div class="legend">' + items.map(function (i) { return '<span><i style="background:' + i.c + (i.o ? ";opacity:" + i.o : "") + '"></i>' + esc(i.l) + "</span>"; }).join("") + "</div>"; };
  var svgOpen = function (W, H, label) { return '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' + esc(label) + '">'; };

  /* ---------- 1. diverging bars (import dependence) ---------- */
  function bars(host, k) {
    var inner = document.createElement("div"); host.appendChild(inner);
    host.insertAdjacentHTML("beforeend", legend([{c: "var(--c2)", l: "Net importer"}, {c: "var(--c3)", l: "Net exporter"}]));
    return function () {
      var W = Math.max(280, inner.clientWidth), H = 220, m = {l: 46, r: 12, t: 12, b: 24}, iw = W - m.l - m.r, ih = H - m.t - m.b;
      var tk = ticks(Math.min(0, Math.min.apply(null, k.values)), Math.max.apply(null, k.values), 4), lo = tk[0], hi = tk[tk.length - 1];
      var gw = iw / Y.length, y = function (v) { return m.t + ih - (v - lo) / (hi - lo) * ih; }, x = function (i) { return m.l + gw * i + gw / 2; };
      var s = svgOpen(W, H, k.name + " by year") + yAxis(m, W, ih, tk, lo, hi, "%") + xYears(m, iw, H, Y.length, x);
      k.values.forEach(function (v, i) { var y0 = y(0), y1 = y(v); s += '<rect class="b" data-i="' + i + '" x="' + (m.l + gw * i + 1.5) + '" y="' + Math.min(y0, y1) + '" width="' + Math.max(2, gw - 3) + '" height="' + Math.max(1, Math.abs(y1 - y0)) + '" rx="1.5" fill="' + (v >= 0 ? "var(--c2)" : "var(--c3)") + '"/>'; });
      inner.innerHTML = s + "</svg>";
      bind(inner, ".b", function (el) { var i = +el.dataset.i; return "<b>" + Y[i] + "</b>" + fmt(k.values[i], 1) + "% " + (k.values[i] >= 0 ? "net imports" : "net exports"); });
    };
  }

  /* ---------- 2. stacked area, used vs idle (gas fleet) ---------- */
  function stackarea(host, k) {
    var inner = document.createElement("div"); host.appendChild(inner);
    host.insertAdjacentHTML("beforeend", legend([{c: "var(--c1)", l: "Output produced"}, {c: "var(--idle)", l: "Idle capacity"}]));
    return function () {
      var W = Math.max(280, inner.clientWidth), H = 220, m = {l: 46, r: 12, t: 12, b: 24}, iw = W - m.l - m.r, ih = H - m.t - m.b, n = Y.length;
      var x = function (i) { return m.l + i * iw / (n - 1); }, y = function (v) { return m.t + ih - v / 100 * ih; };
      var top = k.values.map(function (v, i) { return x(i) + "," + y(v); }), s = svgOpen(W, H, k.name + " by year") + yAxis(m, W, ih, [0, 25, 50, 75, 100], 0, 100, "%") + xYears(m, iw, H, n, x);
      s += '<path d="M' + x(0) + "," + y(0) + "L" + top.join("L") + "L" + x(n - 1) + "," + y(0) + 'Z" fill="var(--c1)" opacity=".85"/>';
      s += '<path d="M' + x(0) + "," + y(100) + "L" + x(n - 1) + "," + y(100) + "L" + top.slice().reverse().join("L") + 'Z" fill="var(--idle)"/>';
      s += '<path d="M' + top.join("L") + '" fill="none" stroke="var(--surface)" stroke-width="1.5"/>';
      s += T(x(n - 1) - 6, y(k.values[n - 1] / 2) + 4, fmt(k.values[n - 1], 0) + "% used", {a: "end", c: "#fff", m: false, w: 600}) + '<line class="cur" y1="' + m.t + '" y2="' + (m.t + ih) + '" stroke="var(--ink)" opacity="0"/><rect class="hit" x="' + m.l + '" y="' + m.t + '" width="' + iw + '" height="' + ih + '" fill="transparent"/>';
      inner.innerHTML = s + "</svg>";
      var hit = inner.querySelector(".hit"), cur = inner.querySelector(".cur");
      hit.addEventListener("pointermove", function (e) { var r = hit.getBoundingClientRect(), i = Math.min(n - 1, Math.max(0, Math.round((e.clientX - r.left) / r.width * (n - 1))));
        cur.setAttribute("x1", x(i)); cur.setAttribute("x2", x(i)); cur.setAttribute("opacity", ".5"); showTip(e, "<b>" + Y[i] + "</b>Produced " + fmt(k.values[i], 1) + "%<br>Idle " + fmt(100 - k.values[i], 1) + "%"); });
      hit.addEventListener("pointerleave", function () { hideTip(); cur.setAttribute("opacity", "0"); });
    };
  }

  /* ---------- 3. decade heatmap (load factor) ---------- */
  function heatmap(host, k) {
    var inner = document.createElement("div"); host.appendChild(inner);
    var lo = Math.min.apply(null, k.values), hi = Math.max.apply(null, k.values);
    host.insertAdjacentHTML("beforeend", '<div class="legend"><span class="ramp"><i></i> low ' + fmt(lo, 0) + "%</span><span>high " + fmt(hi, 0) + "%</span></div>");
    return function () {
      var W = Math.max(280, inner.clientWidth), ml = 58, gap = 3, cw = (W - ml) / 10, ch = 40, top = 18, decs = [2000, 2010, 2020], H = top + decs.length * (ch + gap);
      var s = svgOpen(W, H, k.name + " by year, decade grid");
      for (var c = 0; c < 10; c++) s += T(ml + c * cw + cw / 2, 11, "+" + c);
      decs.forEach(function (d, r) {
        s += T(ml - 8, top + r * (ch + gap) + ch / 2 + 4, d + "s", {a: "end", c: "var(--ink2)", m: false, w: 600});
        for (var c2 = 0; c2 < 10; c2++) { var i = Y.indexOf(d + c2); if (i < 0) continue; var v = k.values[i], t = (v - lo) / (hi - lo), op = .1 + .9 * t;
          s += '<g class="cell" data-i="' + i + '"><rect x="' + (ml + c2 * cw + gap / 2) + '" y="' + (top + r * (ch + gap)) + '" width="' + (cw - gap) + '" height="' + ch + '" rx="4" fill="var(--c1)" opacity="' + op + '"/>' +
            T(ml + c2 * cw + cw / 2, top + r * (ch + gap) + ch / 2 + 4, fmt(v, cw < 36 ? 0 : 1), {c: op > .55 ? "#fff" : "var(--ink)", w: 600, m: false, s: 12}) + "</g>"; }
      });
      inner.innerHTML = s + "</svg>";
      bind(inner, ".cell", function (el) { var i = +el.dataset.i; return "<b>" + Y[i] + "</b>Load factor " + fmt(k.values[i], 1) + "%"; });
    };
  }

  /* ---------- 4. connected scatter (GDP vs electricity demand) ---------- */
  function connected(host, k) {
    var inner = document.createElement("div"); host.appendChild(inner), P = EX.intensity_path;
    host.insertAdjacentHTML("beforeend", legend([{c: "var(--c1)", l: "Year (darker = later)"}, {c: "var(--ink3)", l: "2000 intensity (kWh per $)", o: .7}]));
    return function () {
      var W = Math.max(280, inner.clientWidth), H = 260, m = {l: 46, r: 16, t: 22, b: 38}, iw = W - m.l - m.r, ih = H - m.t - m.b;
      var tx = ticks(Math.min.apply(null, P.gdp_bn_usd) * .98, Math.max.apply(null, P.gdp_bn_usd), 5), ty = ticks(0, Math.max.apply(null, P.demand_twh), 5), xlo = tx[0], xhi = tx[tx.length - 1], ylo = ty[0], yhi = ty[ty.length - 1];
      var X = function (v) { return m.l + (v - xlo) / (xhi - xlo) * iw; }, Yy = function (v) { return m.t + ih - (v - ylo) / (yhi - ylo) * ih; };
      var s = svgOpen(W, H, "Electricity demand against GDP, each year") + yAxis(m, W, ih, ty, ylo, yhi, "");
      tx.forEach(function (v) { s += '<line x1="' + X(v) + '" x2="' + X(v) + '" y1="' + m.t + '" y2="' + (m.t + ih) + '" stroke="var(--grid)"/>' + T(X(v), H - 20, fmt(v, 0)); });
      s += T(m.l + iw / 2, H - 4, "GDP, billion US$ (constant 2015)", {m: false, c: "var(--ink2)"}) + T(m.l - 6, 11, "TWh", {a: "end", s: 10});
      var slope = P.demand_twh[0] / P.gdp_bn_usd[0], xe = Math.min(xhi, yhi / slope);
      s += '<line x1="' + X(xlo) + '" y1="' + Yy(slope * xlo) + '" x2="' + X(xe) + '" y2="' + Yy(slope * xe) + '" stroke="var(--ink3)" stroke-dasharray="4 3" opacity=".8"/>';
      s += '<path d="M' + P.gdp_bn_usd.map(function (g, i) { return X(g) + "," + Yy(P.demand_twh[i]); }).join("L") + '" fill="none" stroke="var(--c1)" stroke-width="1.4" opacity=".55"/>';
      P.gdp_bn_usd.forEach(function (g, i) { s += '<circle class="pt" data-i="' + i + '" cx="' + X(g) + '" cy="' + Yy(P.demand_twh[i]) + '" r="' + ([0, Y.length - 1].indexOf(i) >= 0 ? 5 : 3.6) + '" fill="var(--c1)" opacity="' + (.25 + .75 * i / (Y.length - 1)) + '" stroke="var(--surface)" stroke-width="1"/>'; });
      [[2000, -8, 14, "end"], [2010, 8, 14, "start"], [2020, -8, 16, "end"], [2025, -8, -9, "end"]].forEach(function (l) { var i = Y.indexOf(l[0]); s += T(X(P.gdp_bn_usd[i]) + l[1], Yy(P.demand_twh[i]) + l[2], l[0], {a: l[3], c: "var(--ink)", w: 700, m: false, s: 12}); });
      inner.innerHTML = s + "</svg>";
      bind(inner, ".pt", function (el) { var i = +el.dataset.i; return "<b>" + Y[i] + "</b>GDP " + fmt(P.gdp_bn_usd[i], 1) + " bn US$<br>Demand " + fmt(P.demand_twh[i], 1) + " TWh<br>" + fmt(k.values[i], 0) + " kWh per $1,000"; });
    };
  }

  /* ---------- 5. ranking bars vs peers (carbon intensity) ---------- */
  function rank(host, k) {
    var inner = document.createElement("div"); host.appendChild(inner);
    var rows = EX.peers.slice().sort(function (a, b) { return a.value - b.value; }), pos = rows.map(function (r) { return r.name; }).indexOf("Tunisia") + 1;
    host.insertAdjacentHTML("beforeend", '<div class="legend"><span>Tunisia ranks <b>' + pos + "</b> of " + rows.length + " (1 = lowest CO₂ per kWh)</span></div>");
    return function () {
      var W = Math.max(280, inner.clientWidth), rh = 21, H = rows.length * rh + 6, ml = 86, mr = 70, mx = Math.max.apply(null, rows.map(function (r) { return r.value; }));
      var s = svgOpen(W, H, "Carbon intensity, Tunisia and peers");
      rows.forEach(function (r, i) { var y = 3 + i * rh, w = (W - ml - mr) * r.value / mx, hl = r.name === "Tunisia";
        s += T(ml - 8, y + 14, esc(r.name), {a: "end", c: "var(--ink)", m: false, s: 12, w: hl ? 700 : 400}) + '<rect class="rk" data-i="' + i + '" x="' + ml + '" y="' + (y + 2) + '" width="' + w + '" height="' + (rh - 6) + '" rx="2" fill="' + (hl ? "var(--c2)" : "var(--peer)") + '"/>' +
          T(ml + w + 6, y + 14, fmt(r.value, 0) + (r.year < 2025 ? " (" + r.year + ")" : ""), {a: "start", c: "var(--ink)", w: hl ? 700 : 400, s: 11.5}); });
      inner.innerHTML = s + "</svg>";
      bind(inner, ".rk", function (el) { var r = rows[+el.dataset.i]; return "<b>" + esc(r.name) + "</b>" + fmt(r.value, 0) + " g CO₂/kWh, " + r.year; });
    };
  }

  /* ---------- 6. stacked columns by source (renewables share) ---------- */
  function stackcols(host, k) {
    var inner = document.createElement("div"); host.appendChild(inner);
    var cols = {Solar: "var(--c4)", Wind: "var(--c1)", Hydro: "var(--c3)", "Bio and other": "var(--peer)"}, names = Object.keys(EX.renewable_sources).filter(function (n) { return Math.max.apply(null, EX.renewable_sources[n]) > 0; });
    host.insertAdjacentHTML("beforeend", legend(names.map(function (n) { return {c: cols[n], l: n}; })));
    return function () {
      var W = Math.max(280, inner.clientWidth), H = 220, m = {l: 46, r: 12, t: 12, b: 24}, iw = W - m.l - m.r, ih = H - m.t - m.b, n = Y.length;
      var tot = Y.map(function (_, i) { return names.reduce(function (a, s) { return a + EX.renewable_sources[s][i]; }, 0); }), tk = ticks(0, Math.max.apply(null, tot), 4), hi = tk[tk.length - 1];
      var gw = iw / n, y = function (v) { return m.t + ih - v / hi * ih; }, x = function (i) { return m.l + gw * i + gw / 2; };
      var s = svgOpen(W, H, "Renewables share by source") + yAxis(m, W, ih, tk, 0, hi, "%") + xYears(m, iw, H, n, x);
      for (var i = 0; i < n; i++) { var acc = 0; names.forEach(function (nm) { var v = EX.renewable_sources[nm][i]; if (v <= 0) return; s += '<rect x="' + (m.l + gw * i + 1.5) + '" y="' + y(acc + v) + '" width="' + Math.max(2, gw - 3) + '" height="' + Math.max(.5, y(acc) - y(acc + v)) + '" fill="' + cols[nm] + '"/>'; acc += v; }); }
      s += '<rect class="hit" x="' + m.l + '" y="' + m.t + '" width="' + iw + '" height="' + ih + '" fill="transparent"/>';
      inner.innerHTML = s + "</svg>";
      var hit = inner.querySelector(".hit");
      hit.addEventListener("pointermove", function (e) { var r = hit.getBoundingClientRect(), i = Math.min(n - 1, Math.max(0, Math.floor((e.clientX - r.left) / r.width * n)));
        showTip(e, "<b>" + Y[i] + "</b>" + names.slice().reverse().map(function (nm) { return '<span style="display:flex;justify-content:space-between;gap:14px"><span><i class="dot" style="background:' + cols[nm] + '"></i>' + nm + "</span><span>" + fmt(EX.renewable_sources[nm][i], 2) + "%</span></span>"; }).join("") + "Total " + fmt(tot[i], 2) + "%"); });
      hit.addEventListener("pointerleave", hideTip);
    };
  }

  var RENDER = {bars: bars, stackarea: stackarea, heatmap: heatmap, connected: connected, rank: rank, stackcols: stackcols}, P;
  var TYPE = {bars: "Diverging bars", stackarea: "Stacked area", heatmap: "Heatmap", connected: "Connected scatter", rank: "Peer ranking", stackcols: "Stacked columns"};

  var cards = document.getElementById("cards");
  D.kpis.forEach(function (k, n) {
    var el = document.createElement("article"); el.className = "card";
    el.innerHTML = '<h2>' + (n + 1) + " · " + esc(k.name) + ' <span class="type">' + TYPE[k.chart] + '</span></h2><p class="q">' + esc(k.question) + "</p>" +
      '<div class="top"><div class="val">' + fmt(k.latest, k.decimals) + "<small>" + esc(k.unit) + " · " + k.last_year + '</small></div><div class="chips">' + chip("since " + k.first_year, k, k.change_total) + chip("last 5 years", k, k.change_5y) + "</div></div>" +
      '<div class="chart"></div><p class="read">' + esc(k.reading) + '</p><div class="meta"><p><code>' + esc(k.formula) + "</code></p><p>Why it matters: " + esc(k.why) + "</p></div>";
    cards.appendChild(el); draws.push(RENDER[k.chart](el.querySelector(".chart"), k));
  });
  var drawAll = function () { draws.forEach(function (f) { f(); }); }; drawAll();

  document.getElementById("table").innerHTML = "<table><tr><th>Year</th>" + D.kpis.map(function (k) { return "<th>" + esc(k.name) + "</th>"; }).join("") + "</tr>" +
    Y.map(function (yr, i) { return "<tr><td>" + yr + "</td>" + D.kpis.map(function (k) { return "<td>" + fmt(k.values[i], k.decimals) + "</td>"; }).join("") + "</tr>"; }).join("") + "</table>";
  document.getElementById("theme").addEventListener("click", function () {
    var r = document.documentElement, dark = r.getAttribute("data-theme") === "dark" || (!r.getAttribute("data-theme") && matchMedia("(prefers-color-scheme: dark)").matches);
    r.setAttribute("data-theme", dark ? "light" : "dark"); drawAll();
  });
  var rt; addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(drawAll, 120); });
})();
