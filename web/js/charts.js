/* Gráficos SVG sin dependencias externas */
const Charts = (() => {
  const PALETTE = ["#8fbcd4", "#b9c3dd", "#a9c9c0", "#d9c9a8", "#c3b3d1", "#9fb8c9", "#c9b6a6", "#a9c0c9"];
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const fmt = (n) => {
    n = Number(n || 0);
    if (Math.abs(n) >= 1e6) return (n / 1e6).toFixed(1) + "M";
    if (Math.abs(n) >= 1e3) return (n / 1e3).toFixed(1) + "k";
    return n.toFixed(0);
  };
  const money = (n) => "S/ " + Number(n || 0).toLocaleString("es-PE", { maximumFractionDigits: 0 });

  function bars(labels, series, opts = {}) {
    const W = 680, H = opts.height || 230, padL = 46, padR = 12, padT = 14, padB = 28;
    const iw = W - padL - padR, ih = H - padT - padB;
    const max = Math.max(1, ...series.flatMap(s => s.values.map(v => Number(v || 0)))) * 1.06;
    const step = iw / Math.max(1, labels.length);
    const bw = Math.min(26, (step - 12) / Math.max(1, series.length));
    let g = "";
    for (let i = 0; i <= 4; i++) {
      const y = padT + ih - (ih * i / 4);
      g += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="currentColor" stroke-opacity=".08"/>`;
      g += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="currentColor" opacity=".6">${fmt(max * i / 4)}</text>`;
    }
    let body = "";
    labels.forEach((lab, i) => {
      const cx = padL + step * i + step / 2;
      series.forEach((s, j) => {
        const v = Number(s.values[i] || 0);
        const h = Math.max(0, (v / max) * ih);
        const x = cx - (series.length * bw) / 2 + j * bw;
        body += `<rect x="${x}" y="${padT + ih - h}" width="${Math.max(3, bw - 3)}" height="${h}" rx="3" fill="${s.color}" opacity=".9"><title>${esc(s.name)} · ${esc(lab)}: ${money(v)}</title></rect>`;
      });
      body += `<text x="${cx}" y="${H - 8}" text-anchor="middle" font-size="10" fill="currentColor" opacity=".7">${esc(lab)}</text>`;
    });
    const legend = series.map(s => `<span><i style="background:${s.color}"></i>${esc(s.name)}</span>`).join("");
    return `<div><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" preserveAspectRatio="none" style="overflow:hidden">${g}${body}</svg><div class="legend" style="margin-top:8px">${legend}</div></div>`;
  }

  function area(labels, series, opts = {}) {
    if (!labels.length) return `<div class="empty">Sin datos en el período</div>`;
    const W = 680, H = opts.height || 230, padL = 46, padR = 12, padT = 16, padB = 28;
    const iw = W - padL - padR, ih = H - padT - padB;
    const max = Math.max(1, ...series.flatMap(s => s.values.map(v => Number(v || 0)))) * 1.06;
    const n = Math.max(1, labels.length - 1);
    const pt = (i, v) => [padL + (iw * i / n), padT + ih - (ih * Number(v || 0) / max)];
    let g = "";
    for (let i = 0; i <= 4; i++) {
      const y = padT + ih - (ih * i / 4);
      g += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="currentColor" stroke-opacity=".08"/>`;
      g += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="currentColor" opacity=".6">${fmt(max * i / 4)}</text>`;
    }
    let body = "";
    series.forEach((s, si) => {
      const pts = s.values.map((v, i) => pt(i, v));
      const d = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
      if (opts.fill !== false && si === 0) {
        body += `<path d="${d} L ${pts[pts.length - 1][0]} ${padT + ih} L ${pts[0][0]} ${padT + ih} Z" fill="${s.color}" opacity=".10"/>`;
      }
      body += `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>`;
      pts.forEach((p, i) => {
        body += `<circle cx="${p[0]}" cy="${p[1]}" r="3.2" fill="${s.color}"><title>${esc(s.name)} · ${esc(labels[i])}: ${money(s.values[i])}</title></circle>`;
      });
    });
    labels.forEach((lab, i) => {
      if (labels.length > 8 && i % 2) return;
      const x = padL + (iw * i / n);
      body += `<text x="${x}" y="${H - 8}" text-anchor="middle" font-size="10" fill="currentColor" opacity=".7">${esc(lab)}</text>`;
    });
    const legend = series.map(s => `<span><i style="background:${s.color}"></i>${esc(s.name)}</span>`).join("");
    return `<div><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" preserveAspectRatio="none" style="overflow:hidden">${g}${body}</svg><div class="legend" style="margin-top:8px">${legend}</div></div>`;
  }

  function donut(data, opts = {}) {
    const total = data.reduce((a, d) => a + Number(d.value || 0), 0);
    const W = 190, H = 190, R = 74, r = 48, cx = W / 2, cy = H / 2;
    if (total <= 0) return `<div class="empty">Sin datos en el período</div>`;
    let a0 = -Math.PI / 2, paths = "";
    data.forEach((d, i) => {
      const frac = Number(d.value || 0) / total;
      const a1 = a0 + frac * Math.PI * 2;
      const large = frac > .5 ? 1 : 0;
      const p = (ang, rad) => [cx + rad * Math.cos(ang), cy + rad * Math.sin(ang)];
      const [x0, y0] = p(a0, R), [x1, y1] = p(a1, R), [x2, y2] = p(a1, r), [x3, y3] = p(a0, r);
      paths += `<path d="M ${x0} ${y0} A ${R} ${R} 0 ${large} 1 ${x1} ${y1} L ${x2} ${y2} A ${r} ${r} 0 ${large} 0 ${x3} ${y3} Z" fill="${d.color || PALETTE[i % PALETTE.length]}" opacity=".92"><title>${esc(d.label)}: ${money(d.value)} (${(frac * 100).toFixed(1)}%)</title></path>`;
      a0 = a1;
    });
    const legend = data.map((d, i) => `<div style="display:flex;justify-content:space-between;gap:10px;font-size:.78em;padding:4px 0"><span><i style="display:inline-block;width:8px;height:8px;border-radius:3px;background:${d.color || PALETTE[i % PALETTE.length]};margin-right:6px"></i>${esc(d.label)}</span><b style="font-weight:600">${((Number(d.value || 0) / total) * 100).toFixed(0)}%</b></div>`).join("");
    return `<div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">
      <svg viewBox="0 0 ${W} ${H}" width="170" height="170">${paths}<text x="${cx}" y="${cy - 2}" text-anchor="middle" font-size="11" fill="currentColor" opacity=".7">Total</text><text x="${cx}" y="${cy + 16}" text-anchor="middle" font-size="15" font-weight="700" fill="currentColor">${money(total)}</text></svg>
      <div style="flex:1;min-width:150px">${legend}</div></div>`;
  }

  function hbars(data, opts = {}) {
    if (!data.length) return `<div class="empty">Sin datos en el período</div>`;
    const max = Math.max(1, ...data.map(d => Number(d.value || 0)));
    return data.map(d => `<div class="hbar">
      <span title="${esc(d.label)}" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(d.label)}</span>
      <span class="track"><i style="width:${Math.max(2, (Number(d.value || 0) / max) * 100)}%"></i></span>
      <span class="val">${opts.money === false ? fmt(d.value) : money(d.value)}</span></div>`).join("");
  }

  function spark(values, color = "#8fbcd4") {
    const W = 92, H = 34;
    const max = Math.max(1, ...values.map(Number));
    const n = Math.max(1, values.length - 1);
    const pts = values.map((v, i) => `${(W * i / n).toFixed(1)},${(H - (H - 4) * Number(v || 0) / max).toFixed(1)}`);
    return `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><polyline points="${pts.join(" ")}" fill="none" stroke="${color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" opacity=".85"/></svg>`;
  }

  return { bars, area, donut, hbars, spark, PALETTE, money };
})();
