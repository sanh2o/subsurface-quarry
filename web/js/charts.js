/* SubsurfaceQuarry — D3.js v7 Mineral Editorial Charts (Zero external CDNs) */
(function () {
  "use strict";

  const C = {
    ink: "#1F272D",
    muted: "#4C5760",
    grid: "#D3CEC2",
    bg: "#F2EFE8",
    teal: "#1A6B6D",
    terra: "#C0553A",
    ochre: "#B58129",
    sage: "#4B7957",
    indigo: "#445B7E",
  };

  function showTip(evt, title, body) {
    const tip = document.getElementById("tooltip");
    if (!tip) return;
    tip.hidden = false;
    tip.textContent = "";
    const h = document.createElement("div");
    h.className = "tt-h";
    h.textContent = title;
    const b = document.createElement("div");
    b.textContent = body;
    tip.appendChild(h);
    tip.appendChild(b);
    const x = Math.min(window.innerWidth - 315, evt.clientX + 14);
    const y = Math.min(window.innerHeight - 120, evt.clientY + 14);
    tip.style.left = Math.max(8, x) + "px";
    tip.style.top = Math.max(8, y) + "px";
  }

  function hideTip() {
    const tip = document.getElementById("tooltip");
    if (tip) tip.hidden = true;
  }

  /* 1. Sankey-style horizontal mass-flow band chart (Source -> Fine/Coarse -> Concrete) */
  function renderMassFlow(container, macro) {
    container.textContent = "";
    const W = 720, H = 260;
    const svg = d3.select(container).append("svg").attr("viewBox", `0 0 ${W} ${H}`);

    const total = macro.concrete_mt_yr;
    const leftNodes = [
      { id: "rim", label: "Robotic Rim Quarries & C&D", val: macro.coarse_agg_mt_yr + Math.max(0, macro.fine_sand_mt_yr - 120), color: C.teal },
      { id: "river", label: "Sustainable River Sand Cap", val: Math.min(120, macro.fine_sand_mt_yr), color: C.terra },
      { id: "cem", label: "Carbon-Neutral Cement", val: macro.cement_mt_yr, color: C.indigo },
      { id: "wat", label: "Water", val: macro.water_mt_yr, color: C.sage },
    ];
    const rightNodes = [
      { id: "concrete", label: `${macro.multiplier}× Concrete Output`, val: total, color: C.ochre },
    ];

    const yTop = 28, usableH = H - 56, gap = 10;
    const scale = (usableH - gap * (leftNodes.length - 1)) / total;
    let curY = yTop;
    const links = [];
    leftNodes.forEach((n) => {
      n.h = Math.max(6, n.val * scale);
      n.y0 = curY;
      curY += n.h + gap;
    });
    const totalH = curY - gap - yTop;
    let rY = yTop;
    leftNodes.forEach((n) => {
      links.push({ n, ry0: rY, ry1: rY + n.h });
      rY += n.h;
    });

    const lx = 210, lw = 22, rx = 470, rw = 26;
    links.forEach(({ n, ry0, ry1 }) => {
      const path = `M${lx + lw},${n.y0} C${(lx + rx) / 2},${n.y0} ${(lx + rx) / 2},${ry0} ${rx},${ry0} L${rx},${ry1} C${(lx + rx) / 2},${ry1} ${(lx + rx) / 2},${n.y0 + n.h} ${lx + lw},${n.y0 + n.h} Z`;
      svg.append("path")
        .attr("d", path)
        .attr("fill", n.color)
        .attr("fill-opacity", 0.42)
        .attr("stroke", n.color)
        .attr("stroke-width", 0.8)
        .on("mousemove", (e) => showTip(e, n.label, `${(n.val / 1000).toFixed(2)} Gt/yr (${((n.val / total) * 100).toFixed(1)}% of concrete mass)`))
        .on("mouseleave", hideTip);
    });

    leftNodes.forEach((n) => {
      svg.append("rect").attr("x", lx).attr("y", n.y0).attr("width", lw).attr("height", n.h).attr("rx", 2).attr("fill", n.color);
      svg.append("text").attr("x", lx - 10).attr("y", n.y0 + n.h / 2).attr("dy", "0.35em")
        .attr("text-anchor", "end").attr("font-size", 11.5).attr("fill", C.ink).attr("font-weight", 600)
        .text(`${n.label}`);
      svg.append("text").attr("x", lx - 10).attr("y", n.y0 + n.h / 2 + 13)
        .attr("text-anchor", "end").attr("font-size", 10).attr("font-family", "JetBrains Mono, monospace").attr("fill", C.muted)
        .text(`${(n.val / 1000).toFixed(2)} Gt/yr`);
    });

    svg.append("rect").attr("x", rx).attr("y", yTop).attr("width", rw).attr("height", totalH).attr("rx", 2).attr("fill", rightNodes[0].color);
    svg.append("text").attr("x", rx + rw + 12).attr("y", yTop + totalH / 2 - 8)
      .attr("font-size", 13).attr("font-weight", 700).attr("fill", C.ink).text(`${macro.multiplier}× Concrete`);
    svg.append("text").attr("x", rx + rw + 12).attr("y", yTop + totalH / 2 + 10)
      .attr("font-size", 11.5).attr("font-family", "JetBrains Mono, monospace").attr("fill", C.teal)
      .text(`${(total / 1000).toFixed(2)} Gt/yr`);
    svg.append("text").attr("x", rx + rw + 12).attr("y", yTop + totalH / 2 + 27)
      .attr("font-size", 10.5).attr("font-family", "JetBrains Mono, monospace").attr("fill", C.muted)
      .text(`${macro.concrete_b_m3_yr.toFixed(1)} B m³/yr`);
  }

  /* 2. Energy share bars across 1x, 10x, 20x, 30x grid */
  function renderEnergyBars(container, energyRows) {
    container.textContent = "";
    const W = 540, H = 260, m = { top: 24, right: 20, bottom: 44, left: 54 };
    const svg = d3.select(container).append("svg").attr("viewBox", `0 0 ${W} ${H}`);
    const g = svg.append("g").attr("transform", `translate(${m.left},${m.top})`);
    const iw = W - m.left - m.right, ih = H - m.top - m.bottom;

    const maxY = Math.max(40, d3.max(energyRows, (d) => d.total_pct_of_grid) * 1.18);
    const x = d3.scaleBand().domain(energyRows.map((d) => `${d.energy_multiplier}×`)).range([0, iw]).padding(0.28);
    const y = d3.scaleLinear().domain([0, maxY]).range([ih, 0]);

    g.append("g").call(d3.axisLeft(y).ticks(5).tickFormat((d) => `${d}%`)).selectAll("text").style("fill", C.muted);
    g.append("g").attr("transform", `translate(0,${ih})`).call(d3.axisBottom(x));

    energyRows.forEach((d) => {
      const rockH = ih - y(d.earth_moving_pct_of_grid);
      const cemPct = d.total_pct_of_grid - d.earth_moving_pct_of_grid;
      const cemH = y(d.earth_moving_pct_of_grid) - y(d.total_pct_of_grid);
      g.append("rect")
        .attr("x", x(`${d.energy_multiplier}×`)).attr("y", y(d.earth_moving_pct_of_grid))
        .attr("width", x.bandwidth()).attr("height", rockH).attr("fill", C.sage)
        .on("mousemove", (e) => showTip(e, `${d.energy_multiplier}× Grid · Rock Moving`, `Crush+Haul+TBM: ${d.earth_moving_twh.toFixed(0)} TWh (${d.earth_moving_pct_of_grid}% of grid)`))
        .on("mouseleave", hideTip);
      g.append("rect")
        .attr("x", x(`${d.energy_multiplier}×`)).attr("y", y(d.total_pct_of_grid))
        .attr("width", x.bandwidth()).attr("height", Math.max(1, cemH)).attr("fill", C.indigo)
        .on("mousemove", (e) => showTip(e, `${d.energy_multiplier}× Grid · Electric Cement`, `Calcination: ${d.cement_twh.toFixed(0)} TWh (${cemPct.toFixed(1)}% of grid)`))
        .on("mouseleave", hideTip);
      g.append("text")
        .attr("x", x(`${d.energy_multiplier}×`) + x.bandwidth() / 2)
        .attr("y", y(d.total_pct_of_grid) - 6)
        .attr("text-anchor", "middle").attr("font-size", 10.5).attr("font-family", "JetBrains Mono, monospace").attr("fill", C.ink)
        .text(`${d.earth_moving_pct_of_grid.toFixed(1)}% rock`);
    });
    svg.append("text").attr("x", m.left + iw / 2).attr("y", H - 8).attr("text-anchor", "middle")
      .attr("class", "axis-label").text("India 2040–2060 Electricity Grid Multiplier (vs ~1,800 TWh today)");
  }

  /* 3. Waterfall cost bridge ₹1,000 -> ₹100 Cr/km */
  function renderCostBridge(container, bridge) {
    container.textContent = "";
    const W = 740, H = 310, m = { top: 28, right: 20, bottom: 64, left: 60 };
    const svg = d3.select(container).append("svg").attr("viewBox", `0 0 ${W} ${H}`);
    const g = svg.append("g").attr("transform", `translate(${m.left},${m.top})`);
    const iw = W - m.left - m.right, ih = H - m.top - m.bottom;

    const labels = ["2025 Base", "Auto. Adv.", "Fleet/Lining", "Mined Stn.", "24/7 + IDC", "Green Mat.", "Muck Credit", "2050 Target"];
    const x = d3.scaleBand().domain(labels).range([0, iw]).padding(0.24);
    const y = d3.scaleLinear().domain([0, 1100]).range([ih, 0]);

    g.append("g").call(d3.axisLeft(y).ticks(5).tickFormat((d) => `₹${d}`));
    g.append("g").attr("transform", `translate(0,${ih})`).call(d3.axisBottom(x))
      .selectAll("text").attr("transform", "rotate(-18)").style("text-anchor", "end");

    bridge.forEach((b, i) => {
      const yTop = b.type === "start" ? y(b.end_cr_km) : y(b.start_cr_km);
      const yBot = b.type === "start" ? y(0) : y(b.end_cr_km);
      const col = b.type === "start" ? C.indigo : (b.type === "credit" ? C.sage : C.teal);
      g.append("rect")
        .attr("x", x(labels[i])).attr("y", yTop)
        .attr("width", x.bandwidth()).attr("height", Math.max(3, yBot - yTop))
        .attr("rx", 2).attr("fill", col)
        .on("mousemove", (e) => showTip(e, b.label, `${b.delta_cr_km > 0 ? "" : ""}${b.delta_cr_km} Cr/km → ₹${b.end_cr_km} Cr/km. ${b.note}`))
        .on("mouseleave", hideTip);
      g.append("text")
        .attr("x", x(labels[i]) + x.bandwidth() / 2).attr("y", yTop - 6)
        .attr("text-anchor", "middle").attr("font-size", 10.5).attr("font-family", "JetBrains Mono, monospace")
        .attr("font-weight", 600).attr("fill", col)
        .text(b.type === "start" ? "₹1,000" : `${b.delta_cr_km}`);
      if (i < bridge.length - 1) {
        g.append("line")
          .attr("x1", x(labels[i]) + x.bandwidth()).attr("x2", x(labels[i + 1]))
          .attr("y1", y(b.end_cr_km)).attr("y2", y(b.end_cr_km))
          .attr("stroke", C.muted).attr("stroke-dasharray", "3,3").attr("stroke-width", 0.9);
      }
    });
    // Final bar
    const fCol = C.ochre;
    g.append("rect").attr("x", x(labels[7])).attr("y", y(100))
      .attr("width", x.bandwidth()).attr("height", y(0) - y(100)).attr("rx", 2).attr("fill", fCol)
      .on("mousemove", (e) => showTip(e, "2050 Target Corridor", "₹100 Cr/km in real 2025 INR (10× cost drop)"))
      .on("mouseleave", hideTip);
    g.append("text").attr("x", x(labels[7]) + x.bandwidth() / 2).attr("y", y(100) - 6)
      .attr("text-anchor", "middle").attr("font-size", 10.5).attr("font-family", "JetBrains Mono, monospace")
      .attr("font-weight", 700).attr("fill", C.ink).text("₹100 Cr");
  }

  /* 4. Transport crossover line chart (0-300 km) */
  function renderTransportCurves(container, transport) {
    container.textContent = "";
    const W = 760, H = 340, m = { top: 24, right: 24, bottom: 48, left: 62 };
    const svg = d3.select(container).append("svg").attr("viewBox", `0 0 ${W} ${H}`);
    const g = svg.append("g").attr("transform", `translate(${m.left},${m.top})`);
    const iw = W - m.left - m.right, ih = H - m.top - m.bottom;

    const pts = transport.curves;
    const x = d3.scaleLinear().domain([0, 300]).range([0, iw]);
    const y = d3.scaleLinear().domain([180, 940]).range([ih, 0]);

    g.append("g").call(d3.axisLeft(y).ticks(6).tickFormat((d) => `₹${d}`));
    g.append("g").attr("transform", `translate(0,${ih})`).call(d3.axisBottom(x).ticks(6).tickFormat((d) => `${d} km`));

    const series = [
      { key: "etruck", label: "40t E-Truck", color: C.terra, dash: null },
      { key: "conveyor", label: "Pipe Conveyor", color: C.ochre, dash: null },
      { key: "rail", label: "Electric Rail", color: C.indigo, dash: null },
      { key: "barge", label: "Electric Barge", color: C.sage, dash: null },
      { key: "cavern", label: "Urban Cavern (net lease)", color: C.teal, dash: "7,4" },
    ];
    const line = d3.line().x((d) => x(d.km)).y((d) => y(d.v));
    series.forEach((s) => {
      const data = pts.filter((r) => r[s.key] !== null).map((r) => ({ km: r.km, v: r[s.key] }));
      g.append("path").datum(data).attr("d", line).attr("fill", "none")
        .attr("stroke", s.color).attr("stroke-width", 2.5)
        .attr("stroke-dasharray", s.dash || "none");
    });

    // Crosshair hover guide
    const vline = g.append("line").attr("y1", 0).attr("y2", ih).attr("stroke", C.ink).attr("stroke-dasharray", "3,3").attr("opacity", 0);
    g.append("rect").attr("width", iw).attr("height", ih).attr("fill", "transparent")
      .on("mousemove", (e) => {
        const [mx] = d3.pointer(e);
        const km = Math.max(0, Math.min(300, Math.round(x.invert(mx) / 10) * 10));
        const row = pts.find((r) => r.km === km);
        if (!row) return;
        vline.attr("x1", x(km)).attr("x2", x(km)).attr("opacity", 0.55);
        showTip(e, `${km} km One-Way Haul`, `E-Truck ₹${row.etruck}/t · Conveyor ₹${row.conveyor}/t · Rail ₹${row.rail}/t · Barge ₹${row.barge}/t · Cavern ₹${row.cavern ?? "N/A"}/t`);
      })
      .on("mouseleave", () => { vline.attr("opacity", 0); hideTip(); });

    // Crossover dots
    const yc = transport.cavern_delivered_inr_t;
    if (yc !== null) {
      [["etruck", C.terra, "E-truck"], ["conveyor", C.ochre, "Conveyor"]].forEach(([k, col, lbl]) => {
        const dk = transport.breakeven_vs_cavern_km[k];
        if (dk !== null && dk <= 300) {
          g.append("circle").attr("cx", x(dk)).attr("cy", y(yc)).attr("r", 6).attr("fill", col).attr("stroke", C.ink).attr("stroke-width", 1.2);
          g.append("text").attr("x", x(dk)).attr("y", y(yc) - 12).attr("text-anchor", "middle")
            .attr("font-size", 10.5).attr("font-family", "JetBrains Mono, monospace").attr("font-weight", 600).attr("fill", C.ink)
            .text(`${lbl} ${dk} km`);
        }
      });
    }
    svg.append("text").attr("x", m.left + iw / 2).attr("y", H - 8).attr("text-anchor", "middle")
      .attr("class", "axis-label").text("One-Way Quarry-to-City Haul Distance (km) — Real 2025 INR / tonne");
  }

  /* 5. 10-city stacked horizontal portfolio chart */
  function renderCityMatrix(container, cities, selectedId, onSelect) {
    container.textContent = "";
    const W = 820, rowH = 38, H = cities.length * rowH + 54;
    const m = { top: 18, right: 170, bottom: 32, left: 150 };
    const svg = d3.select(container).append("svg").attr("viewBox", `0 0 ${W} ${H}`);
    const g = svg.append("g").attr("transform", `translate(${m.left},${m.top})`);
    const iw = W - m.left - m.right;
    const x = d3.scaleLinear().domain([0, 100]).range([0, iw]);
    const y = d3.scaleBand().domain(cities.map((c) => c.id)).range([0, cities.length * rowH]).padding(0.22);

    g.append("g").attr("transform", `translate(0,${cities.length * rowH})`).call(d3.axisBottom(x).ticks(5).tickFormat((d) => `${d}%`));

    const layers = [
      { k: "urban_tbm_pct", col: C.teal, lbl: "Urban TBM" },
      { k: "functional_caverns_pct", col: C.sage, lbl: "Caverns" },
      { k: "circular_rca_pct", col: C.ochre, lbl: "Circular C&D" },
      { k: "external_rim_quarry_pct", col: C.indigo, lbl: "Rim Quarry" },
    ];

    cities.forEach((c) => {
      const rowG = g.append("g").style("cursor", "pointer").on("click", () => onSelect(c.id));
      let cur = 0;
      layers.forEach((ly) => {
        const val = c.portfolio[ly.k];
        if (val > 0) {
          rowG.append("rect")
            .attr("x", x(cur)).attr("y", y(c.id))
            .attr("width", x(val)).attr("height", y.bandwidth())
            .attr("fill", ly.col)
            .attr("opacity", selectedId === c.id ? 1 : 0.88)
            .on("mousemove", (e) => showTip(e, `${c.name} · ${ly.lbl}`, `${val}% of ${c.demand_2050_mt} Mt/yr (${c.geology_name})`))
            .on("mouseleave", hideTip);
          cur += val;
        }
      });
      svg.append("text").attr("x", m.left - 10).attr("y", m.top + y(c.id) + y.bandwidth() / 2)
        .attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 12)
        .attr("font-weight", selectedId === c.id ? 700 : 600).attr("fill", selectedId === c.id ? C.teal : C.ink)
        .style("cursor", "pointer").text(c.name).on("click", () => onSelect(c.id));
      svg.append("text").attr("x", m.left + iw + 10).attr("y", m.top + y(c.id) + y.bandwidth() / 2)
        .attr("dy", "0.35em").attr("font-size", 10.5).attr("font-family", "JetBrains Mono, monospace").attr("fill", C.muted)
        .text(`${Math.round(c.demand_2050_mt)} Mt · ${c.preferred_external_mode_name}`);
    });
  }

  window.SQCharts = {
    renderMassFlow,
    renderEnergyBars,
    renderCostBridge,
    renderTransportCurves,
    renderCityMatrix,
  };
})();
