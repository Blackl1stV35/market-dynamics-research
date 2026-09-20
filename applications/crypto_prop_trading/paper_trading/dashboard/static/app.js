(function () {
  'use strict';

  // ------------------------------------------------------------------ helpers
  var SVGNS = 'http://www.w3.org/2000/svg';
  var MINUS = '−';
  var DASH = '–';

  function $(sel, root) { return (root || document).querySelector(sel); }

  function setAttrs(e, attrs) {
    if (!attrs) return;
    Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'class') e.setAttribute('class', v);
      else if (k === 'text') e.textContent = v;
      else e.setAttribute(k, v === true ? '' : String(v));
    });
  }
  function appendKids(e, kids) {
    kids.forEach(function (c) {
      if (c === null || c === undefined || c === false) return;
      if (Array.isArray(c)) { appendKids(e, c); return; }
      e.appendChild(c && c.nodeType ? c : document.createTextNode(String(c)));
    });
  }
  function h(tag, attrs) {
    var e = document.createElement(tag);
    setAttrs(e, attrs);
    appendKids(e, Array.prototype.slice.call(arguments, 2));
    return e;
  }
  function sv(tag, attrs) {
    var e = document.createElementNS(SVGNS, tag);
    setAttrs(e, attrs);
    appendKids(e, Array.prototype.slice.call(arguments, 2));
    return e;
  }
  function clear(e) { while (e.firstChild) e.removeChild(e.firstChild); }

  function group(s) { return s.replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function fixed(abs, d) {
    var s = abs.toFixed(d);
    if (d === 0) return group(s);
    var parts = s.split('.');
    return group(parts[0]) + '.' + parts[1];
  }
  function fmtNum(v, d, sign) {
    if (v === null || v === undefined || !isFinite(v)) return DASH;
    var s = fixed(Math.abs(v), d);
    var zero = Number(s.replace(/,/g, '')) === 0;
    return (zero ? '' : (v < 0 ? MINUS : (sign ? '+' : ''))) + s;
  }
  function usd(v, d, sign) {
    if (v === null || v === undefined || !isFinite(v)) return DASH;
    var s = fixed(Math.abs(v), d);
    var zero = Number(s.replace(/,/g, '')) === 0;
    return (zero ? '' : (v < 0 ? MINUS : (sign ? '+' : ''))) + '$' + s;
  }
  function pctFrac(v, d, sign) { return v === null || v === undefined ? DASH : fmtNum(v * 100, d, sign) + '%'; }
  function bpFrac(v, d, sign) { return v === null || v === undefined ? DASH : fmtNum(v * 1e4, d, sign) + ' bp'; }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function hms(sec) {
    var s = Math.abs(Math.round(sec));
    var d = Math.floor(s / 86400); s -= d * 86400;
    var hh = Math.floor(s / 3600); s -= hh * 3600;
    var mm = Math.floor(s / 60); s -= mm * 60;
    return (d ? d + 'd ' : '') + pad2(hh) + ':' + pad2(mm) + ':' + pad2(s);
  }
  function localStamp(iso) {
    if (!iso) return DASH;
    var d = new Date(iso);
    if (isNaN(d.getTime())) return DASH;
    return d.toLocaleString('en-GB', { weekday: 'short', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false });
  }
  function utcStamp(iso) {
    if (!iso) return DASH;
    return iso.replace('T', ' ').replace('Z', ' UTC').replace(/:\d\d(\.\d+)? UTC$/, ' UTC');
  }
  function tone(v, dp) {
    if (v === null || v === undefined || !isFinite(v)) return '';
    var r = dp === undefined ? v : Number(v.toFixed(dp));
    return r === 0 ? '' : (r > 0 ? 'pos' : 'neg');
  }

  // ------------------------------------------------------------------ icons and pills
  var ICON_PATHS = {
    ok: ['M3 8.6l3.2 3.2L13 5'],
    fail: ['M4 4l8 8', 'M12 4l-8 8'],
    warn: ['M8 2.4L14.3 13.4H1.7L8 2.4z', 'M8 6.6v3', 'M8 11.5v.2'],
    na: ['M4 8h8'],
    info: ['M8 4.4V8l2.6 1.6', 'M8 1.9a6.1 6.1 0 1 0 0.01 0z']
  };
  function icon(kind) {
    var svg = sv('svg', { viewBox: '0 0 16 16', 'aria-hidden': 'true', fill: 'none', stroke: 'currentColor', 'stroke-width': '1.8', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
    (ICON_PATHS[kind] || ICON_PATHS.na).forEach(function (d) { svg.appendChild(sv('path', { d: d })); });
    return svg;
  }
  var STATUS_LOOK = {
    pass: ['ok', 'ok', 'Pass'], fail: ['fail', 'fail', 'Fail'], na: ['na', 'na', 'n/a'],
    running: ['ok', 'info', 'Running'], running_alerts: ['warn', 'info', 'Running, alerts'], waiting: ['info', 'info', 'Waiting'],
    complete: ['ok', 'ok', 'Complete'], complete_alerts: ['warn', 'ok', 'Complete, alerts'],
    attention: ['fail', 'warn', 'Attention'], preview: ['warn', 'info', 'Preview'], error: ['fail', 'fail', 'No data']
  };
  function pill(status, label) {
    var look = STATUS_LOOK[status] || STATUS_LOOK.na;
    return h('span', { class: 'pill pill-' + look[0] }, icon(look[1]), label || look[2]);
  }

  // ------------------------------------------------------------------ state
  var S = { run: null, data: null, offsetMs: 0, hidden: {}, view: {}, renderers: {}, timer: null, tick: null, busy: false,
            heavySig: null, runsKey: null, lastOk: null, focusKey: null, uid: 0, reqSeq: 0, ctrl: null, renderedRun: null, flash: '' };

  // ------------------------------------------------------------------ axis maths
  function niceTicks(min, max, count) {
    if (!isFinite(min) || !isFinite(max)) { min = -1; max = 1; }
    if (min === max) { var d = Math.abs(min) || 1; min -= d * 0.5; max += d * 0.5; }
    var span = max - min;
    var raw = span / count;
    var mag = Math.pow(10, Math.floor(Math.log10(raw)));
    var norm = raw / mag;
    var step = (norm < 1.5 ? 1 : norm < 3 ? 2 : norm < 7 ? 5 : 10) * mag;
    var lo = Math.floor(min / step + 1e-9) * step;
    var hi = Math.ceil(max / step - 1e-9) * step;
    var ticks = [];
    for (var v = lo; v <= hi + step * 1e-9; v += step) ticks.push(Math.round(v / step) * step);
    var dec = Math.max(0, -Math.floor(Math.log10(step) + 1e-9));
    return { lo: lo, hi: hi, ticks: ticks, step: step, dec: Math.min(dec, 6) };
  }

  var MARKERS = {
    circle: function (x, y, cls) { return sv('circle', { cx: x, cy: y, r: 3.6, class: 'mk ' + cls }); },
    square: function (x, y, cls) { return sv('rect', { x: x - 3.4, y: y - 3.4, width: 6.8, height: 6.8, class: 'mk ' + cls }); },
    triangle: function (x, y, cls) { return sv('path', { d: 'M' + x + ' ' + (y - 4.4) + 'L' + (x + 4.2) + ' ' + (y + 3.4) + 'L' + (x - 4.2) + ' ' + (y + 3.4) + 'Z', class: 'mk ' + cls }); },
    diamond: function (x, y, cls) { return sv('path', { d: 'M' + x + ' ' + (y - 4.4) + 'L' + (x + 4.4) + ' ' + y + 'L' + x + ' ' + (y + 4.4) + 'L' + (x - 4.4) + ' ' + y + 'Z', class: 'mk ' + cls }); }
  };

  function hatchPattern(id, cls) {
    var p = sv('pattern', { id: id, width: 6, height: 6, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)' });
    p.appendChild(sv('rect', { width: 6, height: 6, class: 'hatchbg ' + cls }));
    p.appendChild(sv('rect', { width: 2.4, height: 6, class: 'hatchbar' }));
    return p;
  }

  function swatch(cls, dash, marker, bar, hatch) {
    var svg = sv('svg', { viewBox: '0 0 26 12', 'aria-hidden': 'true' });
    if (bar) {
      if (marker === 'diamond') { var dm = MARKERS.diamond(13, 6, cls); dm.setAttribute('stroke', 'none'); svg.appendChild(dm); }
      else if (hatch) {
        var pid = 'lg' + (++S.uid);
        var defs = sv('defs');
        defs.appendChild(hatchPattern(pid, cls));
        svg.appendChild(defs);
        svg.appendChild(sv('rect', { x: 6, y: 1, width: 14, height: 10, fill: 'url(#' + pid + ')' }));
      } else svg.appendChild(sv('rect', { x: 6, y: 1, width: 14, height: 10, class: cls, stroke: 'none' }));
      return svg;
    }
    svg.appendChild(sv('line', { x1: 1, y1: 6, x2: 25, y2: 6, class: 'line ' + cls, 'stroke-width': 2, 'stroke-dasharray': dash || null, fill: 'none' }));
    var m = (MARKERS[marker] || MARKERS.circle)(13, 6, cls);
    m.setAttribute('stroke', 'none');
    svg.appendChild(m);
    return svg;
  }

  function tipNode(wrap) {
    var t = h('div', { class: 'tip', hidden: true, role: 'presentation' });
    wrap.appendChild(t);
    return t;
  }

  function hasData(sr) { return sr.values.some(function (v) { return v !== null && v !== undefined && isFinite(v); }); }

  // ------------------------------------------------------------------ legend
  function legendFor(host, o) {
    var ul = h('ul', { class: 'legend' });
    o.series.forEach(function (sr) {
      if (sr.values && !hasData(sr)) return;                        // no data: no legend entry
      var key = o.id + ':' + sr.id;
      var on = !S.hidden[key];
      var b = h('button', { type: 'button', 'aria-pressed': on ? 'true' : 'false', title: 'Show or hide this series' }, swatch(sr.cls, sr.dash, sr.marker, o.bar, sr.hatch), sr.name);
      b.addEventListener('click', function () { S.hidden[key] = on; S.focusKey = key; S.renderers[o.id](); });
      ul.appendChild(h('li', null, b));
      if (S.focusKey === key) { S.focusKey = null; setTimeout(function () { b.focus(); }, 0); }
    });
    host.appendChild(ul);
  }

  // ------------------------------------------------------------------ line chart
  function lineChart(host, o) {
    clear(host);
    if (S.view[o.id] === 'table') { tableView(host, o); return; }
    var anyData = o.series.some(hasData);
    if (anyData && (o.series.length > 1 || o.forceLegend)) legendFor(host, o);
    var n = o.x.length;
    var vis = o.series.filter(function (sr) { return !S.hidden[o.id + ':' + sr.id] && hasData(sr); });
    if (!n || !anyData) {
      host.appendChild(h('div', { class: 'chartmsg', text: o.empty || 'No data yet. The chart fills in after the first snapshot.' }));
      return;
    }
    if (!vis.length) {
      host.appendChild(h('div', { class: 'chartmsg', text: 'All series are hidden. Use the buttons above to show one.' }));
      return;
    }
    var wrap = h('div', { class: 'chart-wrap' });
    host.appendChild(wrap);
    var W = Math.max(280, Math.floor(wrap.clientWidth || host.clientWidth || 560));
    var H = o.height || (W < 480 ? 250 : 290);
    var wide = W >= 520;
    var M = { l: 58, r: (wide && n > 1) ? 66 : 16, t: 12, b: 50 };
    var iw = W - M.l - M.r, ih = H - M.t - M.b;

    var vals = [];
    vis.forEach(function (sr) { sr.values.forEach(function (v) { if (v !== null && v !== undefined && isFinite(v)) vals.push(v); }); });
    (o.include || []).forEach(function (v) { vals.push(v); });
    var yr = niceTicks(Math.min.apply(null, vals), Math.max.apply(null, vals), H < 270 ? 4 : 5);
    var y0 = yr.lo, y1 = yr.hi;
    function ys(v) { return M.t + ih - (v - y0) / (y1 - y0) * ih; }
    var inset = 10;
    function xs(i) { return n === 1 ? M.l + iw / 2 : M.l + inset + i * (iw - 2 * inset) / (n - 1); }

    var svg = sv('svg', { class: 'chart', viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, role: 'img', tabindex: '0', 'aria-label': o.aria || o.title || 'Line chart' });
    (o.zones || []).forEach(function (z) {
      var lo = Math.max(z.lo, y0), hi = Math.min(z.hi, y1);
      if (hi > lo) svg.appendChild(sv('rect', { x: M.l, y: ys(hi), width: iw, height: ys(lo) - ys(hi), class: z.cls || 'zone' }));
    });
    var grid = sv('g', { class: 'grid' });
    yr.ticks.forEach(function (t) { grid.appendChild(sv('line', { x1: M.l, x2: M.l + iw, y1: ys(t), y2: ys(t) })); });
    svg.appendChild(grid);
    if (o.zeroLine && y0 < 0 && y1 > 0) svg.appendChild(sv('line', { x1: M.l, x2: M.l + iw, y1: ys(0), y2: ys(0), class: 'zero' }));
    (o.refs || []).forEach(function (r) {
      if (r.y < y0 || r.y > y1) return;
      svg.appendChild(sv('line', { x1: M.l, x2: M.l + iw, y1: ys(r.y), y2: ys(r.y), class: 'ref' }));
      if (r.label) svg.appendChild(sv('text', { x: M.l + iw - 4, y: ys(r.y) - 4, 'text-anchor': 'end', class: 'reflabel', text: r.label }));
    });
    var ax = sv('g', { class: 'axis' });
    ax.appendChild(sv('line', { x1: M.l, x2: M.l, y1: M.t, y2: M.t + ih }));
    ax.appendChild(sv('line', { x1: M.l, x2: M.l + iw, y1: M.t + ih, y2: M.t + ih }));
    svg.appendChild(ax);
    yr.ticks.forEach(function (t) { svg.appendChild(sv('text', { x: M.l - 8, y: ys(t) + 4, 'text-anchor': 'end', class: 'tick', text: o.yFmt(t, yr.dec) })); });
    var maxLabels = Math.max(2, Math.floor(iw / 56));
    var step = Math.max(1, Math.ceil(n / maxLabels));
    for (var i = 0; i < n; i += step) svg.appendChild(sv('text', { x: xs(i), y: M.t + ih + 16, 'text-anchor': 'middle', class: 'tick', text: o.xShort ? o.xShort(o.x[i]) : o.x[i] }));
    svg.appendChild(sv('text', { x: M.l + iw / 2, y: H - 6, 'text-anchor': 'middle', class: 'axl', text: o.xLabel || '' }));
    svg.appendChild(sv('text', { class: 'axl', 'text-anchor': 'middle', transform: 'translate(13 ' + (M.t + ih / 2) + ') rotate(-90)', text: o.yLabel || '' }));

    var ends = [];
    vis.forEach(function (sr) {
      var d = '', started = false, lastI = -1;
      sr.values.forEach(function (v, i) {
        if (v === null || v === undefined || !isFinite(v)) { started = false; return; }
        d += (started ? 'L' : 'M') + xs(i).toFixed(1) + ' ' + ys(v).toFixed(1);
        started = true;
        lastI = i;
      });
      if (d) svg.appendChild(sv('path', { d: d, class: 'line ' + sr.cls, 'stroke-dasharray': sr.dash || null }));
      sr.values.forEach(function (v, i) {
        if (v === null || v === undefined || !isFinite(v)) return;
        svg.appendChild((MARKERS[sr.marker] || MARKERS.circle)(xs(i), ys(v), sr.cls));
      });
      if (lastI >= 0) ends.push({ y: ys(sr.values[lastI]), text: (o.endFmt || o.yFmt)(sr.values[lastI], yr.dec), x: xs(lastI) });
    });
    if (wide && n > 1) {
      ends.sort(function (a, b) { return a.y - b.y; });
      for (var k = 1; k < ends.length; k++) if (ends[k].y - ends[k - 1].y < 13) ends[k].y = ends[k - 1].y + 13;
      ends.forEach(function (e) { svg.appendChild(sv('text', { x: e.x + 9, y: e.y + 4, class: 'endlabel', text: e.text })); });
    }

    var cross = sv('line', { class: 'cross', y1: M.t, y2: M.t + ih, visibility: 'hidden' });
    svg.appendChild(cross);
    var hot = sv('g');
    svg.appendChild(hot);
    var tip = tipNode(wrap);
    var cur = -1;
    var baseLabel = o.aria || o.title || 'Chart';
    function show(i) {
      if (i < 0 || i >= n) return;
      cur = i;
      cross.setAttribute('x1', xs(i)); cross.setAttribute('x2', xs(i)); cross.setAttribute('visibility', 'visible');
      clear(hot); clear(tip);
      var head = o.xFull ? o.xFull(o.x[i]) : o.x[i];
      tip.appendChild(h('div', { class: 'th', text: head }));
      var spoken = [];
      vis.forEach(function (sr) {
        var v = sr.values[i];
        var txt = v === null || v === undefined ? DASH : (o.tipFmt || o.yFmt)(v, 4);
        if (v !== null && v !== undefined && isFinite(v)) hot.appendChild(sv('circle', { cx: xs(i), cy: ys(v), r: 6, fill: 'none', class: 'line ' + sr.cls, 'stroke-width': 2 }));
        tip.appendChild(h('div', { class: 'tr' }, h('span', { class: 'n' }, h('i', { class: sr.cls }), sr.name), h('span', { class: 'val', text: txt })));
        spoken.push(sr.name + ' ' + txt);
      });
      tip.hidden = false;
      var tw = tip.offsetWidth || 170;
      var px = xs(i) * (wrap.clientWidth / W);
      var left = px + 14;
      if (left + tw > wrap.clientWidth) left = px - tw - 14;
      tip.style.left = Math.max(0, left) + 'px';
      tip.style.top = '6px';
      svg.setAttribute('aria-label', baseLabel + '. ' + head + ': ' + spoken.join(', '));
    }
    function hide() { cross.setAttribute('visibility', 'hidden'); clear(hot); tip.hidden = true; cur = -1; svg.setAttribute('aria-label', baseLabel); }
    function idxAt(evt) {
      var r = svg.getBoundingClientRect();
      var x = (evt.clientX - r.left) * (W / r.width);
      var best = 0, bd = 1e9;
      for (var q = 0; q < n; q++) { var dd = Math.abs(xs(q) - x); if (dd < bd) { bd = dd; best = q; } }
      return best;
    }
    svg.addEventListener('pointermove', function (e) { show(idxAt(e)); });
    svg.addEventListener('pointerdown', function (e) { show(idxAt(e)); });
    svg.addEventListener('pointerleave', function (e) { if (e.pointerType !== 'touch') hide(); });
    svg.addEventListener('blur', hide);
    svg.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { show(cur < 0 ? 0 : Math.min(n - 1, cur + 1)); e.preventDefault(); }
      else if (e.key === 'ArrowLeft') { show(cur < 0 ? n - 1 : Math.max(0, cur - 1)); e.preventDefault(); }
      else if (e.key === 'Escape') hide();
    });
    wrap.insertBefore(svg, tip);
  }

  // ------------------------------------------------------------------ stacked bar chart
  function barChart(host, o) {
    clear(host);
    if (S.view[o.id] === 'table') { tableView(host, o); return; }
    var n = o.x.length;
    if (!n) { host.appendChild(h('div', { class: 'chartmsg', text: o.empty || 'No settled days yet.' })); return; }
    legendFor(host, { id: o.id, bar: true, series: o.comps.concat([{ id: 'net', name: 'Net', cls: 'netlegend', dash: null, marker: 'diamond', values: null }]) });
    var comps = o.comps.filter(function (c) { return !S.hidden[o.id + ':' + c.id]; });
    var showNet = !S.hidden[o.id + ':net'];
    if (!comps.length && !showNet) { host.appendChild(h('div', { class: 'chartmsg', text: 'All series are hidden. Use the buttons above to show one.' })); return; }
    var wrap = h('div', { class: 'chart-wrap' });
    host.appendChild(wrap);
    var W = Math.max(280, Math.floor(wrap.clientWidth || host.clientWidth || 400));
    var H = W < 480 ? 250 : 290;
    var M = { l: 58, r: 12, t: 12, b: 50 };
    var iw = W - M.l - M.r, ih = H - M.t - M.b;
    var maxv = 0, minv = 0;
    for (var i = 0; i < n; i++) {
      var p = 0, q = 0;
      comps.forEach(function (c) { var v = c.values[i] || 0; if (v >= 0) p += v; else q += v; });
      maxv = Math.max(maxv, p, showNet ? (o.net[i] || 0) : 0); minv = Math.min(minv, q, showNet ? (o.net[i] || 0) : 0);
    }
    var yr = niceTicks(minv, maxv, H < 270 ? 4 : 5);
    function ys(v) { return M.t + ih - (v - yr.lo) / (yr.hi - yr.lo) * ih; }
    var band = iw / n;
    var bw = Math.min(46, band * 0.62);
    function cx(i) { return M.l + band * (i + 0.5); }
    var svg = sv('svg', { class: 'chart', viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, role: 'img', tabindex: '0', 'aria-label': o.aria });
    var defs = sv('defs');
    var patIds = {};
    o.comps.forEach(function (c) { if (c.hatch) { patIds[c.id] = 'hp' + (++S.uid); defs.appendChild(hatchPattern(patIds[c.id], c.cls)); } });
    svg.appendChild(defs);
    var grid = sv('g', { class: 'grid' });
    yr.ticks.forEach(function (t) { grid.appendChild(sv('line', { x1: M.l, x2: M.l + iw, y1: ys(t), y2: ys(t) })); });
    svg.appendChild(grid);
    yr.ticks.forEach(function (t) { svg.appendChild(sv('text', { x: M.l - 8, y: ys(t) + 4, 'text-anchor': 'end', class: 'tick', text: o.yFmt(t, yr.dec) })); });
    var ax = sv('g', { class: 'axis' });
    ax.appendChild(sv('line', { x1: M.l, x2: M.l, y1: M.t, y2: M.t + ih }));
    svg.appendChild(ax);
    var maxLabels = Math.max(2, Math.floor(iw / 50));
    var step = Math.max(1, Math.ceil(n / maxLabels));
    for (var k = 0; k < n; k += step) svg.appendChild(sv('text', { x: cx(k), y: M.t + ih + 16, 'text-anchor': 'middle', class: 'tick', text: o.x[k].slice(5) }));
    svg.appendChild(sv('text', { x: M.l + iw / 2, y: H - 6, 'text-anchor': 'middle', class: 'axl', text: o.xLabel }));
    svg.appendChild(sv('text', { class: 'axl', 'text-anchor': 'middle', transform: 'translate(13 ' + (M.t + ih / 2) + ') rotate(-90)', text: o.yLabel }));
    for (var j = 0; j < n; j++) {
      var up = 0, dn = 0;
      comps.forEach(function (c) {
        var v = c.values[j] || 0;
        if (!v) return;
        var from, to;
        if (v >= 0) { from = up; to = up + v; up = to; } else { from = dn; to = dn + v; dn = to; }
        var top = ys(Math.max(from, to)), bot = ys(Math.min(from, to));
        var attrs = { x: cx(j) - bw / 2, y: top, width: bw, height: Math.max(0.5, bot - top) };
        if (c.hatch) { attrs['class'] = 'seg'; attrs.fill = 'url(#' + patIds[c.id] + ')'; } else attrs['class'] = 'seg ' + c.cls;
        svg.appendChild(sv('rect', attrs));
      });
    }
    svg.appendChild(sv('line', { x1: M.l, x2: M.l + iw, y1: ys(0), y2: ys(0), class: 'zero' }));
    if (showNet) o.net.forEach(function (v, jj) { svg.appendChild(MARKERS.diamond(cx(jj), ys(v || 0), 'netmk')); });
    var tip = tipNode(wrap);
    var cross = sv('rect', { class: 'band', visibility: 'hidden', y: M.t, height: ih });
    svg.insertBefore(cross, grid);
    var cur = -1;
    function show(jj) {
      cur = jj;
      cross.setAttribute('x', M.l + band * jj); cross.setAttribute('width', band); cross.setAttribute('visibility', 'visible');
      clear(tip);
      tip.appendChild(h('div', { class: 'th', text: o.x[jj] }));
      var spoken = [];
      o.comps.forEach(function (c) {
        var t = o.tipFmt(c.values[jj]);
        tip.appendChild(h('div', { class: 'tr' }, h('span', { class: 'n' }, h('i', { class: c.cls }), c.name), h('span', { class: 'val', text: t })));
        spoken.push(c.name + ' ' + t);
      });
      tip.appendChild(h('div', { class: 'tr' }, h('span', { class: 'n' }, 'Net'), h('span', { class: 'val', text: o.tipFmt(o.net[jj]) })));
      spoken.push('Net ' + o.tipFmt(o.net[jj]));
      tip.hidden = false;
      var tw = tip.offsetWidth || 190;
      var px = cx(jj) * (wrap.clientWidth / W);
      var left = px + 14; if (left + tw > wrap.clientWidth) left = px - tw - 14;
      tip.style.left = Math.max(0, left) + 'px'; tip.style.top = '6px';
      svg.setAttribute('aria-label', o.aria + '. ' + o.x[jj] + ': ' + spoken.join(', '));
    }
    function hide() { cross.setAttribute('visibility', 'hidden'); tip.hidden = true; cur = -1; svg.setAttribute('aria-label', o.aria); }
    function idx(e) { var r = svg.getBoundingClientRect(); var x = (e.clientX - r.left) * (W / r.width); return Math.max(0, Math.min(n - 1, Math.floor((x - M.l) / band))); }
    svg.addEventListener('pointermove', function (e) { show(idx(e)); });
    svg.addEventListener('pointerdown', function (e) { show(idx(e)); });
    svg.addEventListener('pointerleave', function (e) { if (e.pointerType !== 'touch') hide(); });
    svg.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { show(cur < 0 ? 0 : Math.min(n - 1, cur + 1)); e.preventDefault(); }
      else if (e.key === 'ArrowLeft') { show(cur < 0 ? n - 1 : Math.max(0, cur - 1)); e.preventDefault(); }
      else if (e.key === 'Escape') hide();
    });
    svg.addEventListener('blur', hide);
    wrap.insertBefore(svg, tip);
  }

  // ------------------------------------------------------------------ tables
  function dataTable(cols, rows, caption, name) {
    var thead = h('thead', null, h('tr', null, cols.map(function (c) { return h('th', { scope: 'col', class: c.num ? 'num' : null, text: c.label }); })));
    var tbody = h('tbody');
    rows.forEach(function (r) {
      var tr = h('tr');
      cols.forEach(function (c) {
        var v = c.get(r);
        var td = h('td', { class: c.num ? 'num' : null });
        if (v && v.nodeType) td.appendChild(v);
        else {
          td.textContent = v === null || v === undefined ? DASH : String(v);
          if (c.tone && typeof c.raw === 'function') {
            var t = tone(c.raw(r), c.dp);
            if (t) td.className = (td.className ? td.className + ' ' : '') + t;
          }
        }
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    var capId = caption ? 'cap' + (++S.uid) : null;
    var t = h('table', { 'aria-label': name || null, 'aria-describedby': capId }, thead, tbody);
    return h('div', { class: 'tablebox' }, caption ? h('p', { class: 'tcap', id: capId, text: caption }) : null, h('div', { class: 'tablewrap' }, t));
  }

  function tableView(host, o) {
    var cols = [{ label: o.tableXLabel || 'Date', get: function (r) { return r.x; } }];
    var series = o.series || o.comps;
    series.forEach(function (sr) { cols.push({ label: sr.name, num: true, get: function (r) { var v = r.v[sr.id]; return v === null || v === undefined ? DASH : (o.tipFmt || o.yFmt)(v, 4); } }); });
    if (o.net) cols.push({ label: 'Net', num: true, get: function (r) { return o.tipFmt(r.net); } });
    var rows = o.x.map(function (x, i) {
      var v = {};
      series.forEach(function (sr) { v[sr.id] = sr.values[i]; });
      return { x: x, v: v, net: o.net ? o.net[i] : null };
    });
    host.appendChild(dataTable(cols, rows, 'Chart data: ' + (o.title || ''), 'Chart data: ' + (o.title || '')));
  }

  function register(id, fn) { S.renderers[id] = fn; fn(); }

  // ------------------------------------------------------------------ render sections
  function render(d) {
    renderLight(d);
    var heavy = JSON.stringify([d.arms, d.pnl, d.deltas, d.coverage, d.detail, d.exec, d.delta_dates, d.thresholds, d.log_tail, d.run.name, d.schedule.n_days]);
    if (heavy !== S.heavySig) {
      renderCharts(d);
      renderTables(d);
      $('#log').textContent = d.log_tail && d.log_tail.length ? d.log_tail.join('\n') : 'No run log yet.';
      S.heavySig = heavy;
    }
    var nd = d.schedule.n_days;
    $('#foot-note').textContent = 'Read-only view. This page cannot place orders or change the schedule. ' + nd + ' daily observations validate the pipeline, not the strategy.';
    $('#foot-src').textContent = 'Source: paper_trading/' + d.run.name + '/state.json' + (d.run.state_mtime ? ' (modified ' + utcStamp(d.run.state_mtime) + ')' : ' (not created yet)');
  }

  function renderLight(d) {
    renderHeader(d);
    renderBanner(d);
    renderCards(d);
    renderHealth(d);
    renderAlerts(d);
  }

  function renderHeader(d) {
    var sel = $('#run-select');
    var key = JSON.stringify(d.run.runs || []);
    if (key !== S.runsKey || !sel.options.length) {
      S.runsKey = key;
      clear(sel);
      (d.run.runs || []).forEach(function (r) {
        sel.appendChild(h('option', { value: r.name, text: r.is_live ? 'Live paper test (official)' : r.name + ' (preview)' }));
      });
    }
    sel.value = d.run.name;
    var n = $('#notice');
    var note = d.notice || S.flash;
    if (note) { n.textContent = note; n.hidden = false; } else { n.hidden = true; }
  }

  function renderBanner(d) {
    var b = $('#banner');
    clear(b);
    b.appendChild(pill(d.status));
    b.appendChild(h('span', { class: 'txt', text: d.status_text }));
    var t = d.schedule;
    var retries = (t.retry_times || []).slice(1).join(', ');
    b.appendChild(h('span', { class: 'stamp wrapok', text: 'Window ' + t.start + ' to ' + t.end_date + ' UTC. ' + (d.run.is_live ? 'Runs 00:05 UTC, retries ' + retries + ' UTC.' : 'Replayed dry run, not scheduled.') }));
  }

  function card(k, v, dtext, id) {
    return h('article', { class: 'panel card' }, h('div', { class: 'k', text: k }), h('div', { class: 'v', id: id || null, text: v }), h('div', { class: 'd', text: dtext }));
  }

  function renderCards(d) {
    var c = $('#cards');
    clear(c);
    var s = d.schedule;
    var settled = Math.max(0, s.processed_dates.length - 1);
    c.appendChild(card('Settled days', settled + ' of ' + s.n_days, s.processed_dates.length ? 'Last snapshot ' + s.processed_dates[s.processed_dates.length - 1] : 'No snapshot processed yet'));
    var nextTxt;
    if (s.in_progress_since) nextTxt = 'Run started ' + utcStamp(s.in_progress_since) + ', waiting up to 45 min for the 00:00 UTC snapshot';
    else if (s.next_attempt_utc) nextTxt = 'Next attempt ' + utcStamp(s.next_attempt_utc) + ', local ' + localStamp(s.next_attempt_utc);
    else nextTxt = 'No further runs due';
    c.appendChild(card('Next run', '', nextTxt, 'countdown'));
    var tk = d.task || {};
    var tv, td;
    if (!d.run.is_live) { tv = 'Preview'; td = 'Scheduler status applies to the live run only'; }
    else if (!tk.available) { tv = 'Unknown'; td = 'Task Scheduler status unavailable'; }
    else {
      var r = tk.last_result;
      tv = (tk.state === 'Running' || r === 267009) ? 'Running' : r === 0 ? 'OK' : r === 267011 ? 'Not run yet' : r === 267014 ? 'Timed out' : (r === null || r === undefined) ? DASH : (r > 0 && r < 256) ? 'Exit code ' + r : 'Error 0x' + ((r >>> 0).toString(16).toUpperCase());
      td = 'Last run ' + localStamp(tk.last_run) + '; task state ' + (tk.state || DASH);
    }
    c.appendChild(card('Scheduler', tv, td));
    var meta = d.meta || [];
    var last = meta.length ? meta[meta.length - 1] : null;
    var fv = last && last.latency_min !== null && last.on_time ? fmtNum(last.latency_min, 1) + ' min' : DASH;
    var fd = last ? (last.on_time ? 'after 00:00 UTC when ' + last.date + ' was fetched' : 'late or backfilled runs are not a latency measure') : 'Nothing fetched yet';
    c.appendChild(card('Data latency', fv, fd));
    var prim = d.arms && d.arms.primary;
    if (prim && prim.summary.end_equity !== null) {
      var sm = prim.summary;
      var e = d.expectation || {};
      c.appendChild(card('Primary equity', usd(sm.end_equity, 0), 'Net vs $250,000: ' + usd(sm.net_mtm, 0, true) + ' before exit costs. Return since first snapshot ' + pctFrac(sm.total_return, 2, true) + '. Backtest expects ' + bpFrac(e.mean_daily, 1, true) + ' per day, sd ' + bpFrac(e.sd_daily, 0, false) + '.'));
    } else {
      c.appendChild(card('Primary equity', DASH, 'Appears after the opening snapshot'));
    }
    var hs = d.host || {};
    c.appendChild(card('Host memory free', hs.ram_free_gb !== null && hs.ram_free_gb !== undefined ? fmtNum(hs.ram_free_gb, 2) + ' GB' : DASH, hs.ram_total_gb ? 'of ' + fmtNum(hs.ram_total_gb, 1) + ' GB total, ' + hs.ram_load_pct + '% in use' : 'unavailable'));
    tickCountdown();
  }

  function tickCountdown() {
    var el = $('#countdown');
    if (!el || !S.data) return;
    var s = S.data.schedule;
    var nowServer = Date.now() + S.offsetMs;
    if (s.in_progress_since && nowServer < Date.parse(s.in_progress_since) + 50 * 60000) { el.textContent = 'In progress'; return; }
    if (!s.next_attempt_utc) { el.textContent = DASH; return; }
    var diff = (Date.parse(s.next_attempt_utc) - nowServer) / 1000;
    el.textContent = diff >= 0 ? hms(diff) : 'Due now';
  }

  function renderHealth(d) {
    var ul = $('#health');
    clear(ul);
    (d.health || []).forEach(function (c) {
      ul.appendChild(h('li', null, pill(c.status), h('span', { class: 'nm', text: c.name }), h('span', { class: 'dt', text: c.detail })));
    });
  }

  function renderAlerts(d) {
    var a = $('#alerts');
    clear(a);
    if (!d.alerts || !d.alerts.length) { a.appendChild(h('div', { class: 'empty' }, pill('pass', 'None'), ' No alerts raised.')); return; }
    a.appendChild(h('ul', { class: 'alerts' }, d.alerts.map(function (t) { return h('li', { text: t }); })));
  }

  function renderCharts(d) {
    var arms = d.arms || {};
    var dates = arms.primary ? arms.primary.dates : [];
    function pctSeries(id, name, cls, dash, marker) { var a = arms[id]; return { id: id, name: name, cls: cls, dash: dash, marker: marker, values: a ? a.pct : [] }; }
    var common = { x: dates, xLabel: 'Snapshot date (UTC)', yLabel: 'Change since first snapshot (%)', yFmt: function (v, dec) { return fmtNum(v, Math.min(dec, 3), false) + '%'; }, tipFmt: function (v) { return fmtNum(v, 3, true) + '%'; }, endFmt: function (v) { return fmtNum(v, 2, true) + '%'; }, xShort: function (x) { return x.slice(5); }, zeroLine: true, tableXLabel: 'Snapshot date' };
    register('eq1', function () {
      lineChart($('#eq1'), Object.assign({ id: 'eq1', title: 'Equity, hedged arms', aria: 'Equity change for the three hedged arms', empty: 'No equity history yet. It appears after the first snapshot.',
        series: [pctSeries('primary', 'Primary', 's1', null, 'circle'), pctSeries('const050', 'Fixed 0.50 hedge', 's2', '7 4', 'square'), pctSeries('ethbtc', 'ETH+BTC only', 's3', '2 4', 'triangle')] }, common));
    });
    register('eq2', function () {
      lineChart($('#eq2'), Object.assign({ id: 'eq2', title: 'Hedge effect', aria: 'Primary arm against unhedged GM', empty: 'No equity history yet.',
        series: [pctSeries('primary', 'Primary (hedged)', 's1', null, 'circle'), pctSeries('unhedged', 'Unhedged GM', 's4', '1 5', 'diamond')] }, common));
    });

    var pnl = d.pnl || [];
    var money = function (v) { return usd(v, 0, true); };
    register('pnl', function () {
      barChart($('#pnl'), { id: 'pnl', title: 'Primary daily P&L', aria: 'Primary arm daily profit and loss components in US dollars', x: pnl.map(function (r) { return r.date; }),
        comps: [{ id: 'lp', name: 'LP legs', cls: 's1', values: pnl.map(function (r) { return r.lp; }) }, { id: 'hedge', name: 'Perp hedge', cls: 's2', hatch: true, values: pnl.map(function (r) { return r.hedge; }) },
          { id: 'funding', name: 'Funding', cls: 's3', values: pnl.map(function (r) { return r.funding; }) }, { id: 'costs', name: 'Costs (negative)', cls: 's4', values: pnl.map(function (r) { return r.costs; }) }],
        net: pnl.map(function (r) { return r.net; }), yFmt: money, tipFmt: function (v) { return v === null || v === undefined ? DASH : usd(v, Math.abs(v) < 100 ? 1 : 0, true); }, xLabel: 'Settled day (UTC)', yLabel: 'USD per day', tableXLabel: 'Settled day', empty: 'No settled day yet. The first appears after the second snapshot.' });
    });

    var th = d.thresholds || {};
    var covSeries = ['primary', 'const050', 'ethbtc'].map(function (id, i) {
      return { id: id, name: id === 'primary' ? 'Primary' : id === 'const050' ? 'Fixed 0.50 hedge' : 'ETH+BTC only', cls: 's' + (i + 1), dash: i === 1 ? '7 4' : i === 2 ? '2 4' : null, marker: ['circle', 'square', 'triangle'][i], values: (d.coverage || {})[id] || [] };
    });
    register('cov', function () {
      lineChart($('#cov'), { id: 'cov', title: 'Margin coverage', aria: 'Margin balance as a multiple of the margin requirement, before rotation', empty: 'No coverage history yet.', x: dates, series: covSeries,
        xLabel: 'Snapshot date (UTC)', yLabel: 'Margin balance / requirement (x)', yFmt: function (v, dec) { return fmtNum(v, Math.min(dec, 2), false) + 'x'; }, tipFmt: function (v) { return fmtNum(v, 2, false) + 'x'; }, endFmt: function (v) { return fmtNum(v, 2, false) + 'x'; },
        xShort: function (x) { return x.slice(5); }, include: [0, 2.2], zones: [{ lo: -1e9, hi: th.rot_lo || 0.5, cls: 'zone zone-info' }, { lo: th.rot_hi || 2, hi: 1e9, cls: 'zone zone-info' }],
        refs: [{ y: th.rot_lo || 0.5, label: 'rotate GM into margin below ' + (th.rot_lo || 0.5) }, { y: th.rot_hi || 2, label: 'rotate margin into GM above ' + (th.rot_hi || 2) }], tableXLabel: 'Snapshot date' });
    });

    var ddates = d.delta_dates || [];
    register('delta', function () {
      lineChart($('#delta'), { id: 'delta', title: 'Pool net delta', aria: 'Net delta per one dollar of GM for each pool', empty: 'No delta history yet.', x: ddates,
        series: [{ id: 'ETH', name: 'ETH pool', cls: 's1', dash: null, marker: 'circle', values: (d.deltas || {}).ETH || [] }, { id: 'BTC', name: 'BTC pool', cls: 's2', dash: '7 4', marker: 'square', values: (d.deltas || {}).BTC || [] }, { id: 'SOL', name: 'SOL pool', cls: 's3', dash: '2 4', marker: 'triangle', values: (d.deltas || {}).SOL || [] }],
        xLabel: 'Snapshot date (UTC)', yLabel: 'Net delta per $1 of GM', yFmt: function (v, dec) { return fmtNum(v, Math.min(dec, 3), false); }, tipFmt: function (v) { return fmtNum(v, 3, false); }, endFmt: function (v) { return fmtNum(v, 3, false); },
        xShort: function (x) { return x.slice(5); }, include: [th.delta_lo || 0.25, th.delta_hi || 0.75], zones: [{ lo: -1e9, hi: th.delta_lo || 0.25, cls: 'zone zone-fail' }, { lo: th.delta_hi || 0.75, hi: 1e9, cls: 'zone zone-fail' }], tableXLabel: 'Snapshot date' });
    });

    var titles = { eq1: 'equity of the hedged arms', eq2: 'hedge effect', pnl: 'primary daily profit and loss', cov: 'margin coverage', delta: 'pool net delta' };
    document.querySelectorAll('[data-toggle]').forEach(function (b) {
      var id = b.getAttribute('data-toggle');
      function sync() { b.textContent = S.view[id] === 'table' ? 'Chart' : 'Table'; b.setAttribute('aria-label', b.textContent + ' view of ' + titles[id]); b.removeAttribute('aria-pressed'); }
      sync();
      b.onclick = function () { S.view[id] = S.view[id] === 'table' ? 'chart' : 'table'; sync(); S.renderers[id](); };
    });
  }

  function renderTables(d) {
    var arms = d.arms || {};
    var names = Object.keys(arms);
    var armsHost = $('#arms');
    clear(armsHost);
    if (!names.length) armsHost.appendChild(h('div', { class: 'empty', text: 'No arm has been opened yet.' }));
    else {
      armsHost.appendChild(dataTable([
        { label: 'Arm', get: function (r) { return r.a.label; } },
        { label: 'End equity', num: true, get: function (r) { return usd(r.a.summary.end_equity, 0, false); } },
        { label: 'Return since first snapshot', num: true, get: function (r) { return pctFrac(r.a.summary.total_return, 2, true); }, tone: true, dp: 4, raw: function (r) { return r.a.summary.total_return; } },
        { label: 'Net vs $250k now', num: true, get: function (r) { return usd(r.a.summary.net_mtm, 0, true); }, tone: true, dp: 0, raw: function (r) { return r.a.summary.net_mtm; } },
        { label: 'Net vs $250k after exit', num: true, get: function (r) { return usd(r.a.summary.net_final, 0, true); }, tone: true, dp: 0, raw: function (r) { return r.a.summary.net_final; } },
        { label: 'Mean per day', num: true, get: function (r) { return bpFrac(r.a.summary.mean_daily, 1, true); } },
        { label: 'Sd per day', num: true, get: function (r) { return bpFrac(r.a.summary.sd_daily, 1, false); } },
        { label: 'Rotations', num: true, get: function (r) { return r.a.kind === 'none' ? DASH : String(r.a.summary.rotations); } },
        { label: 'Min coverage before rotation', num: true, get: function (r) { return r.a.kind === 'none' ? DASH : fmtNum(r.a.summary.min_coverage, 2, false) + 'x'; } },
        { label: 'Settled days', num: true, get: function (r) { return String(r.a.summary.settled_days); } }
      ], names.map(function (n) { return { a: arms[n] }; }), 'Equity summary per arm. Return is measured from the first snapshot, after entry costs. Net vs $250k now is mark-to-market before exit costs; the after-exit column fills in when the window completes.', 'Arm summary'));
    }
    var det = $('#detail');
    clear(det);
    var rows = (d.detail || []).slice();
    if (!rows.length) det.appendChild(h('div', { class: 'empty', text: 'No rows yet.' }));
    else det.appendChild(dataTable([
      { label: 'Date', get: function (r) { return r.date; } },
      { label: 'Equity', num: true, get: function (r) { return usd(r.equity, 0, false); } },
      { label: 'Day return', num: true, get: function (r) { return pctFrac(r.ret, 3, true); }, tone: true, dp: 5, raw: function (r) { return r.ret; } },
      { label: 'LP legs', num: true, get: function (r) { return usd(r.lp, 0, true); }, tone: true, dp: 0, raw: function (r) { return r.lp; } },
      { label: 'Perp hedge', num: true, get: function (r) { return usd(r.hedge, 0, true); }, tone: true, dp: 0, raw: function (r) { return r.hedge; } },
      { label: 'Funding', num: true, get: function (r) { return usd(r.funding, 1, true); }, tone: true, dp: 1, raw: function (r) { return r.funding; } },
      { label: 'Costs paid', num: true, get: function (r) { return usd(r.costs, 1, false); } },
      { label: 'Coverage before rotation', num: true, get: function (r) { return r.coverage_pre === null || r.coverage_pre === undefined ? DASH : fmtNum(r.coverage_pre, 2, false) + 'x'; } },
      { label: 'Coverage after', num: true, get: function (r) { return fmtNum(r.coverage, 2, false) + 'x'; } },
      { label: 'Delta ETH', num: true, get: function (r) { return fmtNum(r.D.ETH, 3, false); } },
      { label: 'Delta BTC', num: true, get: function (r) { return fmtNum(r.D.BTC, 3, false); } },
      { label: 'Delta SOL', num: true, get: function (r) { return fmtNum(r.D.SOL, 3, false); } },
      { label: 'Rotated', get: function (r) { return r.rotated ? 'Yes' : 'No'; } }
    ], rows, 'Primary arm, one row per snapshot. Net P&L of a day is LP legs plus perp hedge plus funding minus costs paid at that snapshot.', 'Primary arm by day'));

    var ex = $('#exec');
    clear(ex);
    var er = (d.exec || []).slice().sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
    if (!er.length) ex.appendChild(h('div', { class: 'empty', text: 'No hedge orders yet.' }));
    else {
      var w = dataTable([
        { label: 'Date', get: function (r) { return r.date; } },
        { label: 'Pool', get: function (r) { return r.pool; } },
        { label: 'Side', get: function (r) { return r.side + (r.first_day ? ' (open)' : ''); } },
        { label: 'Order', num: true, get: function (r) { return usd(Math.abs(r.order_usd), 0, false); } },
        { label: 'Position', num: true, get: function (r) { return usd(Math.abs(r.position_usd), 0, false); } },
        { label: 'Executable', get: function (r) { return r.executable === undefined ? DASH : pill(r.executable ? 'pass' : 'na', r.executable ? 'Yes' : 'Skipped'); } },
        { label: 'Held vs target', num: true, get: function (r) { return r.track_err_bp === undefined || r.track_err_bp === null ? DASH : fmtNum(r.track_err_bp, 1, false) + ' bp'; } },
        { label: 'Slippage', num: true, get: function (r) { return r.slip_bp === undefined ? DASH : fmtNum(r.slip_bp, 2, false) + ' bp'; } },
        { label: 'Modeled', num: true, get: function (r) { return r.modeled_slip_bp === undefined ? DASH : fmtNum(r.modeled_slip_bp, 2, false) + ' bp'; } },
        { label: 'Half-spread', num: true, get: function (r) { return r.half_spread_bp === undefined ? DASH : fmtNum(r.half_spread_bp, 2, false) + ' bp'; } }
      ], er, 'Newest first. Skipped means the gap to the target is below the Binance minimum order size, so the residual is carried to the next day. Held vs target is the cumulative gap between the position held and the target.', 'Hedge orders');
      w.querySelector('.tablewrap').className = 'tablewrap tall';
      ex.appendChild(w);
    }
  }

  // ------------------------------------------------------------------ data loading
  function setStamp(txt) { $('#stamp').textContent = txt; }
  function showAlert(msg) { var a = $('#alertbar'); a.textContent = msg; a.hidden = false; }
  function hideAlert() { var a = $('#alertbar'); a.hidden = true; a.textContent = ''; }

  function stampNow() {
    var t = new Date();
    return pad2(t.getHours()) + ':' + pad2(t.getMinutes()) + ':' + pad2(t.getSeconds());
  }

  function coldFailure(msg) {
    var b = $('#banner');
    clear(b);
    b.appendChild(pill('error'));
    b.appendChild(h('span', { class: 'txt', text: 'Could not load dashboard data. ' + msg + '.' }));
    clear($('#cards'));
    setStamp('No data loaded');
  }

  function validShape(d) {
    return !!(d && typeof d === 'object' && d.run && d.run.name && d.schedule && Array.isArray(d.schedule.processed_dates) &&
              Array.isArray(d.health) && d.arms && typeof d.status === 'string');
  }

  function why(e) {
    if (e && e.kind === 'http') return 'The server returned an error (HTTP ' + e.status + ')';
    if (e && e.kind === 'timeout') return 'The server did not answer within 20 seconds';
    if (e && e.kind === 'shape') return 'The server sent an unreadable response';
    return 'The server could not be reached';
  }

  function setBusy(on) {
    var btn = $('#btn-refresh');
    if (on) { btn.setAttribute('aria-disabled', 'true'); btn.textContent = 'Refreshing'; }
    else { btn.removeAttribute('aria-disabled'); btn.textContent = 'Refresh'; }
  }

  function load() {
    if (S.busy) return Promise.resolve();
    S.busy = true;
    var seq = ++S.reqSeq;
    var ctrl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
    S.ctrl = ctrl;
    var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 20000);
    setBusy(true);
    var run = S.run || 'live';
    var retryLive = false;
    var opts = { cache: 'no-store', credentials: 'same-origin' };
    if (ctrl) opts.signal = ctrl.signal;
    return fetch('./api/overview?run=' + encodeURIComponent(run), opts)
      .then(function (r) {
        if (!r.ok) { var e = new Error('http'); e.kind = 'http'; e.status = r.status; throw e; }
        return r.json().catch(function () { var e2 = new Error('shape'); e2.kind = 'shape'; throw e2; });
      })
      .then(function (d) {
        if (seq !== S.reqSeq) return;                              // a newer request (for example a run change) took over
        if (!validShape(d)) { var e = new Error('shape'); e.kind = 'shape'; throw e; }
        if (d.run.name !== S.renderedRun) { S.hidden = {}; S.view = {}; S.heavySig = null; S.renderedRun = d.run.name; }
        var prev = S.data;
        S.data = d;
        try { render(d); } catch (err) { S.data = prev; S.heavySig = null; var e3 = new Error('shape'); e3.kind = 'shape'; throw e3; }
        S.offsetMs = Date.parse(d.server_utc) - Date.now();
        S.run = d.run.name;
        S.lastOk = stampNow();
        hideAlert();
        setStamp('Updated ' + S.lastOk + ' local');
      })
      .catch(function (e) {
        if (seq !== S.reqSeq) return;
        if (e && e.name === 'AbortError') e = { kind: 'timeout' };
        var gone = e && e.kind === 'http' && e.status === 404 && run !== 'live';
        if (gone) {                                               // the selected run no longer exists: say so and show live
          S.flash = 'The run "' + run + '" is no longer available. Showing the live run.';
          S.run = 'live'; retryLive = true;
          try { history.replaceState(null, '', '?run=live'); } catch (err) { /* ignore */ }
        } else if (S.data) {
          showAlert('Data is stale: last updated ' + S.lastOk + ' local. ' + why(e) + '. Showing the last data received.');
          setStamp('Stale since ' + S.lastOk);
        } else {
          coldFailure(why(e));
        }
      })
      .then(function () {
        clearTimeout(timer);
        if (seq !== S.reqSeq) return;
        S.busy = false;
        setBusy(false);
        if (retryLive) load();
      });
  }

  function rerenderCharts() {
    if (!S.data) return;
    Object.keys(S.renderers).forEach(function (id) { S.renderers[id](); });
  }

  // ------------------------------------------------------------------ init
  function applyTheme(t) {
    if (t) document.documentElement.setAttribute('data-theme', t);
    else document.documentElement.removeAttribute('data-theme');
  }
  try { var saved = window.localStorage.getItem('pd-theme'); if (saved === 'light' || saved === 'dark') applyTheme(saved); } catch (e) { /* storage unavailable */ }

  $('#btn-theme').addEventListener('click', function () {
    var cur = document.documentElement.getAttribute('data-theme') || (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    var next = cur === 'dark' ? 'light' : 'dark';
    applyTheme(next);
    try { window.localStorage.setItem('pd-theme', next); } catch (e) { /* storage unavailable */ }
  });
  $('#btn-refresh').addEventListener('click', function () { load(); });
  $('#run-select').addEventListener('change', function (e) {
    S.run = e.target.value;
    S.flash = '';
    if (S.ctrl) { try { S.ctrl.abort(); } catch (err) { /* ignore */ } }
    S.busy = false;                                               // supersede any in-flight refresh
    try { history.replaceState(null, '', '?run=' + encodeURIComponent(S.run)); } catch (err) { /* ignore */ }
    load();
  });
  var q = new URLSearchParams(window.location.search).get('run');
  S.run = q && /^[A-Za-z0-9_\-]{1,64}$/.test(q) ? q : 'live';

  var resizeT = null;
  var lastW = window.innerWidth;
  window.addEventListener('resize', function () {
    clearTimeout(resizeT);
    resizeT = setTimeout(function () { if (window.innerWidth !== lastW) { lastW = window.innerWidth; rerenderCharts(); } }, 150);   // width changes only
  });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) load(); });
  S.timer = setInterval(function () { if (!document.hidden) load(); }, 60000);
  S.tick = setInterval(tickCountdown, 1000);
  load();
})();
