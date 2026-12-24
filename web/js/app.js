/* SubsurfaceQuarry — CSP-strict 8-tab Mineral Editorial Web Observatory */
(function () {
  "use strict";

  /* PARITY_START */
  function evaluateCustomScenario(concreteMult, tbmCostCrKm, geologyId, haulKm, cavernCreditInrT, powerInrKwh) {
    const P = {
      india_cement_mt_yr: 430.0,
      mix_cement_kg_m3: 350.0,
      mix_fine_sand_kg_m3: 700.0,
      mix_coarse_agg_kg_m3: 1150.0,
      bedrock_density_t_m3: 2.75,
      india_grid_twh_yr: 1800.0,
    };
    const S = {
      vsi_crush_kwh_per_t: 5.0,
      urban_vsi_capex_opex_inr_t: 145.0,
      truck_payload_t: 40.0,
    };
    const GEO = {
      deccan_basalt: { tbm_kwh_per_t: 13.0, is_hard_rock: true },
      peninsular_granite: { tbm_kwh_per_t: 14.0, is_hard_rock: true },
      coastal_charnockite: { tbm_kwh_per_t: 13.5, is_hard_rock: true },
      indo_gangetic_alluvium: { tbm_kwh_per_t: 7.5, is_hard_rock: false },
    };
    const MODES = {
      etruck: { kwh: 0.055, non_e: 2.29, term: 35.0 },
      conveyor: { kwh: 0.020, non_e: 1.71, term: 42.0 },
      rail: { kwh: 0.015, non_e: 0.82, term: 105.0 },
      barge: { kwh: 0.011, non_e: 0.53, term: 145.0 },
    };
    const round = (v, d) => {
      const f = Math.pow(10, d);
      return Math.round(v * f) / f;
    };
    const modeCost = (k, d) => MODES[k].term + d * (MODES[k].non_e + MODES[k].kwh * powerInrKwh);
    const geo = GEO[geologyId];

    const cementMt = P.india_cement_mt_yr * concreteMult;
    const concreteM3 = (cementMt * 1e9) / P.mix_cement_kg_m3;
    const aggGt = (concreteM3 * (P.mix_fine_sand_kg_m3 + P.mix_coarse_agg_kg_m3)) / 1e12;
    const rockKm3 = (aggGt * 1e9) / (P.bedrock_density_t_m3 * 1e9);

    const rimBase = 180.0;
    const etruck = rimBase + modeCost("etruck", haulKm);
    const conveyor = rimBase + modeCost("conveyor", haulKm);
    const rail = rimBase + modeCost("rail", haulKm);
    const barge = rimBase + modeCost("barge", haulKm);

    let cavern = null;
    let dStarEtruck = null;
    if (geo.is_hard_rock) {
      const baseProc = S.urban_vsi_capex_opex_inr_t + (S.vsi_crush_kwh_per_t + geo.tbm_kwh_per_t) * powerInrKwh;
      const localFeeder = 18.0 + 5.0 * (2.15 + 0.055 * powerInrKwh);
      const excavPrem = 265.0 * (tbmCostCrKm / 100.0);
      cavern = Math.max(40.0, baseProc + localFeeder + excavPrem - cavernCreditInrT);
      const slopeEt = MODES.etruck.non_e + MODES.etruck.kwh * powerInrKwh;
      dStarEtruck = Math.max(0.0, (cavern - (rimBase + MODES.etruck.term)) / slopeEt);
    }

    const candidates = [["etruck", etruck], ["conveyor", conveyor], ["rail", rail], ["barge", barge]];
    if (cavern !== null) candidates.push(["cavern", cavern]);
    candidates.sort((a, b) => a[1] - b[1]);
    const winnerMode = candidates[0][0];
    const winnerCost = candidates[0][1];

    const grid10x = P.india_grid_twh_yr * 10.0;
    const crushTwh = (aggGt * 1e9 * S.vsi_crush_kwh_per_t) / 1e9;
    const haulTwh = (aggGt * 1e9 * haulKm * 0.022) / 1e9;
    const energyShare10xPct = ((crushTwh + haulTwh) / grid10x) * 100.0;

    const localShare = geo.is_hard_rock ? 0.35 : 0.12;
    const tripsAvoidedM = (50.0 * localShare * 1e6) / S.truck_payload_t / 1e6;

    return {
      agg_gt_yr: round(aggGt, 3),
      solid_rock_km3_yr: round(rockKm3, 3),
      etruck_inr_t: round(etruck, 1),
      conveyor_inr_t: round(conveyor, 1),
      rail_inr_t: round(rail, 1),
      barge_inr_t: round(barge, 1),
      cavern_inr_t: cavern !== null ? round(cavern, 1) : null,
      breakeven_etruck_km: dStarEtruck !== null ? round(dStarEtruck, 1) : null,
      winner_mode: winnerMode,
      winner_cost_inr_t: round(winnerCost, 1),
      energy_share_10x_pct: round(energyShare10xPct, 2),
      trips_avoided_per_50mt_city_m: round(tripsAvoidedM, 3),
    };
  }
  /* PARITY_END */

  const STATE = {
    summary: null,
    scenarios: null,
    lit: null,
    renders: null,
    scaleMult: 15,
    cityFilter: "all",
    selectedCityId: "mumbai",
    turntableTimers: {},
    sim: { mult: 15, tbm: 100, geo: "deccan_basalt", haul: 60, credit: 120, power: 2.0 },
  };

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      Object.entries(attrs).forEach(([k, v]) => {
        if (k === "class") node.className = v;
        else if (k === "text") node.textContent = v;
        else if (v !== null && v !== undefined) node.setAttribute(k, v);
      });
    }
    if (children) {
      (Array.isArray(children) ? children : [children]).forEach((ch) => {
        if (ch === null || ch === undefined) return;
        node.appendChild(typeof ch === "string" ? document.createTextNode(ch) : ch);
      });
    }
    return node;
  }

  function openLightbox(src, caption) {
    const lb = document.getElementById("lightbox");
    const img = document.getElementById("lightbox-img");
    const cap = document.getElementById("lightbox-cap");
    img.src = src;
    img.alt = caption;
    cap.textContent = caption;
    lb.hidden = false;
  }

  function stopTimers() {
    Object.values(STATE.turntableTimers).forEach((id) => clearInterval(id));
    STATE.turntableTimers = {};
  }

  function buildTurntable(slug, title, caption, totalFrames) {
    let idx = 0;
    let showingBp = false;
    const pad = (n) => String(n).padStart(2, "0");
    const frameUrl = (n) => `assets/renders/${slug}_frames/f_${pad(n)}.webp`;
    const bpUrl = `assets/renders/${slug}_blueprint.svg`;

    const img = el("img", { src: frameUrl(0), alt: title });
    img.addEventListener("click", () => openLightbox(img.src, title));
    const stage = el("div", { class: "tt-stage" }, img);
    const slider = el("input", { type: "range", min: "0", max: String(totalFrames - 1), value: "0", "aria-label": `${title} rotation frame` });
    const readout = el("span", { class: "mono", style: "font-size:11.5px;min-width:56px;", text: "0° / 360°" });
    const playBtn = el("button", { type: "button", class: "btn sm", text: "Play" });
    const bpBtn = el("button", { type: "button", class: "btn sm", text: "SVG Blueprint" });

    const setFrame = (n) => {
      idx = ((n % totalFrames) + totalFrames) % totalFrames;
      showingBp = false;
      img.classList.remove("bp-img");
      img.src = frameUrl(idx);
      slider.value = String(idx);
      readout.textContent = `${Math.round((idx / totalFrames) * 360)}° / 360°`;
      bpBtn.classList.remove("active");
    };

    slider.addEventListener("input", () => setFrame(Number(slider.value)));
    playBtn.addEventListener("click", () => {
      if (STATE.turntableTimers[slug]) {
        clearInterval(STATE.turntableTimers[slug]);
        delete STATE.turntableTimers[slug];
        playBtn.textContent = "Play";
        playBtn.classList.remove("active");
      } else {
        playBtn.textContent = "Pause";
        playBtn.classList.add("active");
        STATE.turntableTimers[slug] = setInterval(() => setFrame(idx + 1), 160);
      }
    });
    bpBtn.addEventListener("click", () => {
      showingBp = !showingBp;
      if (showingBp) {
        if (STATE.turntableTimers[slug]) {
          clearInterval(STATE.turntableTimers[slug]);
          delete STATE.turntableTimers[slug];
          playBtn.textContent = "Play";
          playBtn.classList.remove("active");
        }
        img.src = bpUrl;
        img.classList.add("bp-img");
        bpBtn.classList.add("active");
        readout.textContent = "3-View CAD";
      } else {
        setFrame(idx);
      }
    });

    return el("div", { class: "turntable" }, [
      el("h3", { text: title }),
      el("p", { style: "font-size:13px;color:var(--ink-2);margin:0 0 10px;", text: caption }),
      stage,
      el("div", { class: "tt-controls" }, [playBtn, slider, readout, bpBtn]),
    ]);
  }

  function kpi(label, val, sub, cls) {
    return el("div", { class: "card kpi" }, [
      el("div", { class: "label", text: label }),
      el("div", { class: `val ${cls || ""}`, text: val }),
      el("div", { class: "sub", text: sub }),
    ]);
  }

  /* ---- TAB 1: OVERVIEW ---- */
  function renderOverview(app) {
    const h = STATE.summary.headline;
    app.appendChild(el("div", { class: "chapter-head" }, [
      el("p", { class: "kicker", text: "Chapter 1 · Positive Abundance Engineering Audit" }),
      el("h1", { text: "Mining Your Own City’s Bedrock" }),
      el("p", { class: "thesis", text: "In a 2040–2060 India with 10–30× renewable energy, carbon-neutral concrete, and an 80% drop in construction costs, concrete surges 10–20× — turning sand and stone logistics into the true bottleneck. When TBMs fall from ₹1,000 to ₹100 Cr/km, can tunneling beneath cities turn infrastructure into a closed-loop rock quarry?" }),
    ]));

    app.appendChild(el("div", { class: "grid grid-4" }, [
      kpi("15× Annual Aggregate", `${h.agg_15x_gt_yr.toFixed(1)} Gt/yr`, `${h.river_overshoot_15x}× India’s sustainable river sand`, "terra"),
      kpi("TBM Target & Credit", `₹${h.tbm_cost_2050_cr_km} Cr/km`, `12.5m basalt bore yields ₹${h.tbm_125m_credit_cr_km} Cr/km net credit`, "teal"),
      kpi("Truck Break-Even d*", `${h.breakeven_etruck_km} km`, `Conveyor parity ${h.breakeven_conveyor_km} km vs urban cavern`, "ochre"),
      kpi("Rock Energy Share", `${h.earth_energy_share_10x_pct}%`, `Of 10× grid (18,000 TWh/yr); energy is NOT the wall`, "sage"),
    ]));

    const heroImg = el("img", { src: "assets/renders/urban_subsurface_cutaway.webp", alt: "2050 hard-rock Indian megacity subsurface cutaway" });
    heroImg.addEventListener("click", () => openLightbox(heroImg.src, "Blender 4.2.3 Cycles Hero: 2050 Hard-Rock Indian Megacity Subsurface Cutaway"));
    app.appendChild(el("div", { class: "hero-frame mt-20" }, [
      heroImg,
      el("div", { class: "hero-cap" }, [
        el("span", null, [el("strong", { text: "Blender 4.2.3 Cycles Cutaway · " }), "Stacked twin 6.5 m metro bores (amber), 12.5 m expressway, 15 m stormwater/water tunnel (teal), functional subsurface data cavern, and enclosed zero-dust VSI hoist tower."]),
        el("span", { class: "mono", text: "Click to zoom" }),
      ]),
    ]));

    app.appendChild(el("div", { class: "legend-pills" }, [
      el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#B58129" }), "Twin 6.5m Metro (amber)"]),
      el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#1A6B6D" }), "15m Water / Stormwater (teal)"]),
      el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#4B7957" }), "Functional Subsurface Cavern"]),
      el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#C0553A" }), "Zero-Dust Urban VSI Silo"]),
    ]));

    app.appendChild(el("div", { class: "grid grid-2 mt-20" }, [
      el("div", { class: "card" }, [
        el("p", { class: "kicker", text: "The Honest Synthesis" }),
        el("h2", { text: "Tunnels solve cities, not the whole country" }),
        el("p", { text: `Even at 10×–20× more tunneling nationwide (2,200–4,400 km/yr), linear bores supply only ${h.linear_tbm_10x_share_pct}%–${h.linear_tbm_20x_share_pct}% of India’s 15× national aggregate appetite. The breakthrough is regional: in hard-rock megacities (Mumbai, Bengaluru, Hyderabad, Pune), pairing linear tunnels with functional subsurface caverns replaces 22%–37% of urban demand locally and eliminates millions of heavy truck trips.` }),
        el("div", { class: "callout", text: "Rule of thumb: Energy is abundant; geology and haul distance govern every tonne of Earth moved." }),
      ]),
      el("div", { class: "card" }, [
        el("p", { class: "kicker", text: "Empirical vs. Scenario Discipline" }),
        el("h2", { text: "What is measured vs. assumed" }),
        el("p", null, [el("span", { class: "badge badge-emp", text: "EMPIRICAL 2025" }), " India cement output (~430 Mt/yr), IS 456 concrete mix (350/700/1150/175 kg/m³), sustainable river sand cap (~0.12 Gt/yr), ₹1,000 Cr/km metro bore benchmark, and real metro bedrock lithologies."]),
        el("p", { style: "margin-top:8px;" }, [el("span", { class: "badge badge-scn", text: "SCENARIO 2040–2060" }), " 10–20× concrete growth, 10–30× renewable/nuclear/fusion-era electricity (₹2/kWh), ₹100 Cr/km autonomous TBMs, covered overland pipe conveyors, and China infrastructure-saturated by the early 2030s."]),
      ]),
    ]));
  }

  /* ---- TAB 2: 10-20x SCALE ---- */
  function renderScale(app) {
    app.appendChild(el("div", { class: "chapter-head" }, [
      el("p", { class: "kicker", text: "Chapter 2 · Material Appetite & Energy Abundance" }),
      el("h1", { text: "How Big Is a 10–20× Concrete India?" }),
      el("p", { class: "thesis", text: "Switch the annual concrete multiplier below to inspect exact IS 456 mass flows, solid bedrock cube volumes, river-sand exhaustion, and how little of a 10–30× clean electricity grid is consumed by crushing and hauling rock." }),
    ]));

    const ctrl = el("div", { class: "ctrl-bar" }, el("span", { class: "mono", style: "font-size:12px;", text: "Concrete Multiplier:" }));
    const kpiRow = el("div", { class: "grid grid-4" });
    const flowCard = el("div", { class: "card" }, [el("h3", { text: "Exact Annual Mass-Flow Balance (Gt/yr)" }), el("div", { class: "chart-box", id: "sq-flow" })]);
    const energyCard = el("div", { class: "card" }, [el("h3", { text: "Share of 1×–30× Indian Grid (%)" }), el("div", { class: "chart-box", id: "sq-energy" })]);

    const refresh = (mult) => {
      STATE.scaleMult = mult;
      ctrl.querySelectorAll("button").forEach((b) => b.classList.toggle("active", Number(b.dataset.m) === mult));
      const macro = STATE.summary.macro_scenarios.find((r) => r.multiplier === mult);
      kpiRow.textContent = "";
      [
        kpi("Annual Aggregate", `${macro.total_agg_gt_yr.toFixed(2)} Gt/yr`, `${macro.solid_rock_km3_yr.toFixed(2)} km³ solid rock/yr`, "teal"),
        kpi("20-Year Cumulative", `${macro.cum_20yr_agg_gt.toFixed(0)} Gt`, `Cube edge: ${macro.cum_20yr_cube_edge_km.toFixed(2)} km`, "ochre"),
        kpi("M-Sand Needed", `${macro.msand_required_gt_yr.toFixed(2)} Gt/yr`, `River sand covers just ${macro.river_share_of_sand_pct}%`, "terra"),
        kpi("40t Truck Equivalent", `${macro.loaded_40t_trips_billions_yr.toFixed(2)} B/yr`, "Loaded trips/yr if moved purely by truck", "sage"),
      ].forEach((n) => kpiRow.appendChild(n));
      window.SQCharts.renderMassFlow(document.getElementById("sq-flow"), macro);
      const eRows = STATE.summary.energy_matrix.filter((r) => r.concrete_multiplier === mult);
      window.SQCharts.renderEnergyBars(document.getElementById("sq-energy"), eRows);
    };

    [10, 15, 20].forEach((m) => {
      const btn = el("button", { type: "button", class: `btn ${m === STATE.scaleMult ? "active" : ""}`, "data-m": String(m), text: `${m}× Concrete` });
      btn.addEventListener("click", () => refresh(m));
      ctrl.appendChild(btn);
    });

    app.appendChild(ctrl);
    app.appendChild(kpiRow);
    app.appendChild(el("div", { class: "grid grid-2 mt-20" }, [flowCard, energyCard]));
    app.appendChild(el("div", { class: "mt-20" }, buildTurntable("india_rock_cube", "Sculta CAD: Proportional India Bedrock Volume Cubes", "Left → right: 20× linear TBM yield (0.58 km edge, teal), 1 km skyline towers (sage), 2025 baseline (0.94 km), 10×/yr (2.02 km), 20×/yr (2.55 km), and 20-year 15× cumulative spire (6.28 km edge).", 24)));
    refresh(STATE.scaleMult);
  }

  /* ---- TAB 3: TBM BRIDGE ---- */
  function renderTbm(app) {
    app.appendChild(el("div", { class: "chapter-head" }, [
      el("p", { class: "kicker", text: "Chapter 3 · Tunneling Cost Curve & Co-Production" }),
      el("h1", { text: "From ₹1,000 Cr/km to ₹100 Cr/km" }),
      el("p", { class: "thesis", text: "A six-lever engineering waterfall explains how autonomous continuous boring, modular mined stations, collapsed financing duration, and closed-loop muck reuse could drop hard-rock urban tunneling 10× in real 2025 INR." }),
    ]));

    app.appendChild(el("div", { class: "card" }, [
      el("h3", { text: "₹1,000 → ₹100 Cr/km Urban Corridor Waterfall (Hover bars for details)" }),
      el("div", { class: "chart-box", id: "sq-bridge" }),
    ]));

    const tRows = STATE.summary.tbm_yields.deccan_basalt.map((r) => el("tr", null, [
      el("td", { text: `${r.label} (${r.outer_diam_m} m)` }),
      el("td", { class: "num", text: `${r.excav_mt_km.toFixed(3)} Mt` }),
      el("td", { class: "num", text: `${r.lining_self_consumption_pct.toFixed(1)}%` }),
      el("td", { class: "num", text: `${r.net_surplus_mt_km.toFixed(3)} Mt` }),
      el("td", { class: "num", text: `₹${r.net_credit_cr_km.toFixed(2)} Cr` }),
      el("td", { class: "num", text: `${r.credit_pct_of_100cr.toFixed(1)}%` }),
    ]));

    const natRows = STATE.summary.national_tunnel_scale.map((n) => el("tr", null, [
      el("td", { text: `${n.tunnel_multiplier}× (${n.annual_km} km/yr)` }),
      el("td", { class: "num", text: `${n.hard_rock_km} km` }),
      el("td", { class: "num", text: `${n.net_usable_gt_yr.toFixed(3)} Gt/yr` }),
      el("td", { class: "num", text: `${n.share_of_national_demand_pct.toFixed(2)}%` }),
      el("td", { class: "num", text: `₹${n.implied_capex_lakh_cr_yr.toFixed(2)} L Cr` }),
    ]));

    app.appendChild(el("div", { class: "grid grid-2 mt-20" }, [
      el("div", { class: "card" }, [
        el("h3", { text: "Single-Bore Yield & Credit (Deccan Basalt)" }),
        el("div", { class: "tbl-wrap" }, el("table", null, [
          el("thead", null, el("tr", null, ["Tunnel Class", "Excav/km", "Lining %", "Net/km", "Credit/km", "% of ₹100 Cr"].map((s, i) => el("th", { class: i > 0 ? "num" : "", text: s })))),
          el("tbody", null, tRows),
        ])),
      ]),
      el("div", { class: "card" }, [
        el("h3", { text: "National Scale Honesty Check (15× Concrete)" }),
        el("p", { style: "font-size:13px;color:var(--ink-2);margin:0 0 8px;", text: "Linear bores alone cover <2% of national demand — functional caverns & rim quarries handle the rest." }),
        el("div", { class: "tbl-wrap" }, el("table", null, [
          el("thead", null, el("tr", null, ["National Boring", "Hard-Rock", "Net Yield", "% of 15×", "Capex/yr"].map((s, i) => el("th", { class: i > 0 ? "num" : "", text: s })))),
          el("tbody", null, natRows),
        ])),
      ]),
    ]));

    app.appendChild(el("div", { class: "mt-20" }, buildTurntable("tbm_mass_balance", "Sculta CAD: 12.5 m TBM Mass-Balance Exploded Cutaway", "Intact basalt face → terracotta disc-cutter shield → continuous ochre conveyor → 10% segmental concrete lining ring → VSI crusher → 72% coarse (teal) + 14% M-sand (sage) + 14% rock-flour filler (ochre).", 24)));
    window.SQCharts.renderCostBridge(document.getElementById("sq-bridge"), STATE.summary.cost_bridge);
  }

  /* ---- TAB 4: MOVING EARTH ---- */
  function renderTransport(app) {
    const tc = STATE.summary.transport;
    const sat = tc.highway_saturation_50mt;
    app.appendChild(el("div", { class: "chapter-head" }, [
      el("p", { class: "kicker", text: "Chapter 4 · Transport Physics" }),
      el("h1", { text: "The Distance of Moving Earth" }),
      el("p", { class: "thesis", text: "Aggregate is cheap to crush and expensive to carry. In an electrified 2050 India (₹2/kWh power), haul distance alone decides whether autonomous e-trucks, covered overland pipe conveyors, heavy-haul unit rail, coastal barges, or mining under a city wins." }),
    ]));

    app.appendChild(el("div", { class: "grid grid-4" }, [
      kpi("E-Truck → Conveyor", `${tc.mode_crossovers_km.etruck_to_conveyor} km`, "Pipe conveyor beats 40t tippers beyond ~11 km", "ochre"),
      kpi("Conveyor → Rail", `${tc.mode_crossovers_km.conveyor_to_rail} km`, "Electrified unit rail wins long alluvial hauls", "indigo"),
      kpi("Cavern vs E-Truck", `${tc.breakeven_vs_cavern_km.etruck} km`, "Net of ₹120/t subsurface vault lease credit", "teal"),
      kpi("50 Mt/yr by Truck", `${sat.both_ways_trucks_per_hr}/hr`, `One 40t loaded tipper every ${sat.interval_seconds_loaded} s`, "terra"),
    ]));

    app.appendChild(el("div", { class: "card mt-20" }, [
      el("h3", { text: "Delivered Aggregate Cost vs. Distance (0–300 km · Real 2025 INR/t)" }),
      el("div", { class: "chart-box", id: "sq-transport" }),
      el("div", { class: "legend-pills" }, [
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#C0553A" }), "Autonomous 40t E-Truck"]),
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#B58129" }), "Covered Pipe Conveyor"]),
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#445B7E" }), "Electrified Unit Rail"]),
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#4B7957" }), "Coastal Electric Barge"]),
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#1A6B6D" }), "Urban Cavern (net lease)"]),
      ]),
    ]));

    app.appendChild(el("div", { class: "mt-20" }, buildTurntable("haul_corridor_modes", "Sculta CAD: 4 Earth-Moving Corridors (10 Mt/yr Schematic)", "Front → back: 6-lane autonomous e-truck highway (terracotta), elevated covered pipe conveyor (ochre), electrified unit rail with overhead catenary (slate indigo), and zero-footprint urban park + vertical hoist silo (teal).", 24)));
    window.SQCharts.renderTransportCurves(document.getElementById("sq-transport"), tc);
  }

  /* ---- TAB 5: 10-CITY GEOLOGY ---- */
  function renderCities(app) {
    app.appendChild(el("div", { class: "chapter-head" }, [
      el("p", { class: "kicker", text: "Chapter 5 · Geological Reality Check" }),
      el("h1", { text: "10-City Indian Bedrock & Supply Atlas" }),
      el("p", { class: "thesis", text: "India splits sharply into two construction worlds: Peninsular hard-rock shield cities that can mine their own basalt or granite, and deep Indo-Gangetic alluvial plains that yield zero coarse rock and must rely on unit rail or coastal barges." }),
    ]));

    const splitImg = el("img", { src: "assets/renders/basalt_vs_alluvium.webp", alt: "Peninsular basalt vs Indo-Gangetic alluvium split cutaway" });
    splitImg.addEventListener("click", () => openLightbox(splitImg.src, "Blender 4.2.3 Cycles: Peninsular Shield Basalt (Left) vs. Indo-Gangetic Alluvium (Right)"));
    app.appendChild(el("div", { class: "hero-frame" }, [
      splitImg,
      el("div", { class: "hero-cap" }, [
        el("span", null, [el("strong", { text: "Left — Hard-Rock Shield (Mumbai/Bengaluru): " }), "TBM bores feed local aggregate directly. ", el("strong", { text: "Right — Deep Alluvium (Delhi/Kolkata): " }), "Slurry bores yield zero coarse rock; elevated electric unit rail delivers rim stone."]),
        el("span", { class: "mono", text: "Click to zoom" }),
      ]),
    ]));

    const ctrl = el("div", { class: "ctrl-bar mt-20" }, el("span", { class: "mono", style: "font-size:12px;", text: "Filter Geology:" }));
    const chartCard = el("div", { class: "card" }, [
      el("h3", { text: "2050 Sustainable Aggregate Supply Mix (Click any city to inspect)" }),
      el("div", { class: "chart-box", id: "sq-city-chart" }),
      el("div", { class: "legend-pills" }, [
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#1A6B6D" }), "Urban TBM Muck"]),
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#4B7957" }), "Functional Caverns"]),
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#B58129" }), "Circular C&D / RCA"]),
        el("span", { class: "pill" }, [el("span", { class: "dot", style: "background:#445B7E" }), "Robotic Rim Quarry"]),
      ]),
    ]);
    const drawer = el("div", { id: "sq-city-drawer" });

    const drawCity = () => {
      const list = STATE.summary.cities.filter((c) => {
        if (STATE.cityFilter === "hard") return c.is_hard_rock;
        if (STATE.cityFilter === "alluv") return !c.is_hard_rock;
        if (STATE.cityFilter === "coastal") return c.coastal;
        return true;
      });
      if (!list.some((c) => c.id === STATE.selectedCityId) && list.length) {
        STATE.selectedCityId = list[0].id;
      }
      ctrl.querySelectorAll("button").forEach((b) => b.classList.toggle("active", b.dataset.f === STATE.cityFilter));
      window.SQCharts.renderCityMatrix(document.getElementById("sq-city-chart"), list, STATE.selectedCityId, (id) => {
        STATE.selectedCityId = id;
        drawCity();
      });
      const sel = list.find((c) => c.id === STATE.selectedCityId);
      drawer.textContent = "";
      if (sel) {
        drawer.appendChild(el("div", { class: "drawer" }, [
          el("div", { style: "display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;" }, [
            el("h2", { style: "margin:0;", text: `${sel.name} — ${sel.state}` }),
            el("span", { class: `badge ${sel.is_hard_rock ? "badge-hard" : "badge-alluv"}`, text: `${sel.geology_name} · ${sel.overburden_m} m overburden` }),
          ]),
          el("p", { style: "color:var(--ink-2);margin:0 0 12px;", text: sel.notes }),
          el("div", { class: "grid grid-4" }, [
            el("div", { class: "card-sub" }, [el("div", { class: "label mono", style: "font-size:10.5px;color:var(--muted)", text: "2050 15× DEMAND" }), el("div", { class: "mono", style: "font-size:20px;font-weight:600;", text: `${sel.demand_2050_mt} Mt/yr` })]),
            el("div", { class: "card-sub" }, [el("div", { class: "label mono", style: "font-size:10.5px;color:var(--muted)", text: "RIM QUARRY RING" }), el("div", { class: "mono", style: "font-size:20px;font-weight:600;", text: `${sel.quarry_ring_km} km` })]),
            el("div", { class: "card-sub" }, [el("div", { class: "label mono", style: "font-size:10.5px;color:var(--muted)", text: "E-TRUCK TRIPS SAVED" }), el("div", { class: "mono", style: "font-size:20px;font-weight:600;color:var(--teal);", text: `${sel.truck_trips_eliminated_m_yr} M/yr` })]),
            el("div", { class: "card-sub" }, [el("div", { class: "label mono", style: "font-size:10.5px;color:var(--muted)", text: "ANNUAL HAUL SAVINGS" }), el("div", { class: "mono", style: "font-size:20px;font-weight:600;color:var(--sage);", text: `₹${Number(sel.annual_transport_savings_cr).toLocaleString()} Cr` })]),
          ]),
        ]));
      }
    };

    [["all", "All 10 Cities"], ["hard", "Hard-Rock Shield (6)"], ["alluv", "Alluvial Plains (4)"], ["coastal", "Coastal Access (3)"]].forEach(([f, lbl]) => {
      const b = el("button", { type: "button", class: `btn ${STATE.cityFilter === f ? "active" : ""}`, "data-f": f, text: lbl });
      b.addEventListener("click", () => { STATE.cityFilter = f; drawCity(); });
      ctrl.appendChild(b);
    });

    app.appendChild(ctrl);
    app.appendChild(chartCard);
    app.appendChild(drawer);
    drawCity();
  }

  /* ---- TAB 6: 3D STUDIO ---- */
  function renderStudio(app) {
    app.appendChild(el("div", { class: "chapter-head" }, [
      el("p", { class: "kicker", text: "Chapter 6 · Dual-Engine Visual Studio" }),
      el("h1", { text: "Blender Cycles Cutaways & Sculta CAD Assemblies" }),
      el("p", { class: "thesis", text: "Following our StudioVisual per-shot rule: Blender 4.2.3 Cycles renders photorealistic rock strata, lighting, and interiors, while pure-Rust Sculta 0.4.7 produces exact watertight CAD turntables and 3-view orthographic SVG blueprints in seconds." }),
    ]));

    const bCards = [
      { slug: "urban_subsurface_cutaway", title: "1. 2050 Hard-Rock Megacity Subsurface", cap: "Stacked metro, highway, stormwater bores + functional cavern + zero-dust vertical VSI hoist shaft." },
      { slug: "basalt_vs_alluvium", title: "2. Peninsular Basalt vs. Indo-Gangetic Alluvium", cap: "Local rock quarry yield on the left vs. wet slurry + elevated electric unit-rail viaduct on the right." },
      { slug: "robotic_quarry_vs_cavern", title: "3. Solar Robotic Rim Quarry vs. Subsurface Cavern", cap: "Terraced basalt benches + solar canopy + pipe conveyor vs. undisturbed green park over vaulted bays." },
    ].map((item) => {
      const im = el("img", { src: `assets/renders/${item.slug}.webp`, alt: item.title });
      im.addEventListener("click", () => openLightbox(im.src, item.title));
      return el("div", { class: "hero-frame" }, [
        im,
        el("div", { class: "hero-cap" }, [el("span", null, [el("strong", { text: `${item.title}: ` }), item.cap])]),
      ]);
    });

    app.appendChild(el("div", { class: "grid grid-3" }, bCards));

    app.appendChild(el("div", { class: "grid grid-3 mt-20" }, [
      buildTurntable("tbm_mass_balance", "TBM Mass-Balance Assembly", "Exploded 12.5 m cutter shield, lining self-use & aggregate output blocks.", 24),
      buildTurntable("haul_corridor_modes", "4 Haul Corridors (10 Mt/yr)", "Highway e-trucks, pipe conveyor, electric rail & urban hoist silo.", 24),
      buildTurntable("india_rock_cube", "Bedrock Volume Cubes (km³)", "True proportional comparison from 2025 to 20-year 15× cumulative spire.", 24),
    ]));

    if (STATE.renders) {
      const rows = [
        ...(STATE.renders.blender || []).map((r) => el("tr", null, [
          el("td", { text: r.slug }), el("td", { text: r.engine }), el("td", { class: "mono", text: `${r.resolution} · ${r.samples} spp` }), el("td", { class: "num", text: `${r.wall_seconds} s` }),
        ])),
        ...(STATE.renders.sculta || []).map((r) => el("tr", null, [
          el("td", { text: r.slug }), el("td", { text: r.engine }), el("td", { class: "mono", text: `${r.frames} frames + SVG` }), el("td", { class: "num", text: `${r.wall_seconds} s` }),
        ])),
      ];
      app.appendChild(el("div", { class: "card mt-20" }, [
        el("h3", { text: "Render Provenance Ledger (Measured Wall Times)" }),
        el("div", { class: "tbl-wrap" }, el("table", null, [
          el("thead", null, el("tr", null, ["Asset", "Engine", "Spec", "Wall Time"].map((s, i) => el("th", { class: i === 3 ? "num" : "", text: s })))),
          el("tbody", null, rows),
        ])),
      ]));
    }
  }

  /* ---- TAB 7: SIMULATOR ---- */
  function renderSimulator(app) {
    app.appendChild(el("div", { class: "chapter-head" }, [
      el("p", { class: "kicker", text: "Chapter 7 · Live Physics Lab (JS/Python Parity Tested)" }),
      el("h1", { text: "2040–2060 Scenario & City Optimizer" }),
      el("p", { class: "thesis", text: "Adjust concrete appetite, autonomous TBM cost, local bedrock geology, quarry haul distance, subsurface cavern lease credit, and renewable electricity price to see which supply mode wins in real 2025 INR/tonne." }),
    ]));

    const outBox = el("div", { id: "sim-out" });
    const makeSlider = (id, lbl, min, max, step, val, fmt, onChange) => {
      const span = el("span", { text: fmt(val) });
      const inp = el("input", { type: "range", id, min: String(min), max: String(max), step: String(step), value: String(val) });
      inp.addEventListener("input", () => {
        const v = Number(inp.value);
        span.textContent = fmt(v);
        onChange(v);
        update();
      });
      return el("div", { class: "sim-field" }, [el("label", { for: id }, [lbl, span]), inp]);
    };

    const geoSel = el("select", { id: "sim-geo" }, [
      ["deccan_basalt", "Deccan Basalt (Mumbai, Pune, Nagpur)"],
      ["peninsular_granite", "Peninsular Granite / Gneiss (Bengaluru, Hyderabad)"],
      ["coastal_charnockite", "Coastal Charnockite (Chennai)"],
      ["indo_gangetic_alluvium", "Indo-Gangetic Alluvium (Delhi-NCR, Kolkata, Ganga Plain)"],
    ].map(([v, t]) => el("option", { value: v, text: t })));
    geoSel.value = STATE.sim.geo;
    geoSel.addEventListener("change", () => { STATE.sim.geo = geoSel.value; update(); });

    const controls = el("div", { class: "card" }, [
      el("h3", { text: "Parameters" }),
      el("div", { class: "sim-field" }, [el("label", { for: "sim-geo", text: "City Bedrock Geology" }), geoSel]),
      makeSlider("sim-mult", "Concrete Multiplier", 5, 25, 1, STATE.sim.mult, (v) => `${v}×`, (v) => STATE.sim.mult = v),
      makeSlider("sim-tbm", "Autonomous TBM Cost", 50, 500, 10, STATE.sim.tbm, (v) => `₹${v} Cr/km`, (v) => STATE.sim.tbm = v),
      makeSlider("sim-haul", "Rim Quarry Distance", 10, 250, 5, STATE.sim.haul, (v) => `${v} km`, (v) => STATE.sim.haul = v),
      makeSlider("sim-cred", "Cavern Lease Credit", 0, 300, 10, STATE.sim.credit, (v) => `₹${v}/t`, (v) => STATE.sim.credit = v),
      makeSlider("sim-pwr", "Renewable Power Price", 1, 6, 0.25, STATE.sim.power, (v) => `₹${v.toFixed(2)}/kWh`, (v) => STATE.sim.power = v),
    ]);

    const update = () => {
      const r = evaluateCustomScenario(STATE.sim.mult, STATE.sim.tbm, STATE.sim.geo, STATE.sim.haul, STATE.sim.credit, STATE.sim.power);
      const labels = { etruck: "40t E-Truck", conveyor: "Pipe Conveyor", rail: "Electric Unit Rail", barge: "Coastal Barge", cavern: "Urban Cavern Quarry" };
      outBox.textContent = "";
      outBox.appendChild(el("div", { class: "grid grid-2" }, [
        kpi("Winning Mode", labels[r.winner_mode], `₹${r.winner_cost_inr_t}/t delivered (incl. rock face)`, "teal"),
        kpi("E-Truck Break-Even d*", r.breakeven_etruck_km !== null ? `${r.breakeven_etruck_km} km` : "N/A (Alluvium)", r.breakeven_etruck_km !== null ? "Urban cavern beats trucks past d*" : "No local coarse rock in alluvium", "ochre"),
        kpi("National Aggregate", `${r.agg_gt_yr.toFixed(2)} Gt/yr`, `${r.solid_rock_km3_yr.toFixed(2)} km³ solid rock/yr`, "sage"),
        kpi("10× Grid Energy Share", `${r.energy_share_10x_pct}%`, `${r.trips_avoided_per_50mt_city_m} M truck trips/yr saved per 50 Mt city`, "indigo"),
      ]));
      const rows = [
        ["Autonomous 40t E-Truck", r.etruck_inr_t, "etruck"],
        ["Covered Pipe Conveyor", r.conveyor_inr_t, "conveyor"],
        ["Electrified Unit Rail", r.rail_inr_t, "rail"],
        ["Coastal Electric Barge", r.barge_inr_t, "barge"],
        ["Urban Subsurface Cavern", r.cavern_inr_t, "cavern"],
      ].map(([nm, val, k]) => el("tr", { class: r.winner_mode === k ? "selected" : "" }, [
        el("td", { text: nm }),
        el("td", { class: "num", text: val !== null ? `₹${val.toFixed(1)}/t` : "Infeasible" }),
        el("td", { class: "mono", text: r.winner_mode === k ? "LOWEST COST" : "—" }),
      ]));
      outBox.appendChild(el("div", { class: "card mt-16" }, [
        el("h3", { text: "Delivered Cost Comparison (Real 2025 INR/tonne)" }),
        el("div", { class: "tbl-wrap" }, el("table", null, [
          el("thead", null, el("tr", null, [el("th", { text: "Mode" }), el("th", { class: "num", text: "Delivered Cost" }), el("th", { text: "Status" })])),
          el("tbody", null, rows),
        ])),
      ]));
    };

    app.appendChild(el("div", { class: "grid grid-2" }, [controls, outBox]));
    update();
  }

  /* ---- TAB 8: PAPER & SHORT ---- */
  function renderPaper(app) {
    app.appendChild(el("div", { class: "chapter-head" }, [
      el("p", { class: "kicker", text: "Chapter 8 · Short Script, Monograph & Verified Literature" }),
      el("h1", { text: "Technical Monograph & Literature Ledger" }),
      el("p", { class: "thesis", text: "Includes the 1-minute Short-equivalent script (2026-12-19 owner priority), embedded Tectonic-compiled PDF technical monograph, and 12 live OpenAlex DOI-verified peer-reviewed references." }),
    ]));

    app.appendChild(el("div", { class: "card" }, [
      el("div", { style: "display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px;" }, [
        el("h3", { style: "margin:0;", text: "Technical Monograph PDF (arXiv-style Tectonic Build)" }),
        el("a", { class: "btn active", href: "paper/subsurface_quarry_india_2050.pdf", target: "_blank", rel: "noopener", text: "Open Full PDF ↗" }),
      ]),
      el("iframe", { class: "pdf-embed", src: "paper/subsurface_quarry_india_2050.pdf", title: "SubsurfaceQuarry Technical Monograph PDF" }),
    ]));

    app.appendChild(el("div", { class: "card mt-20" }, [
      el("h3", { text: "Short-Equivalent Script (48 s · 124 words · No render/upload)" }),
      el("p", { style: "font-size:13.5px;color:var(--ink-2);", text: "“If cheap renewable power makes India pour fifteen times more concrete by 2050, it needs 34.1 billion tonnes of rock and sand every year — 107.5 times what rivers can replace sustainably. Crushing and moving that rock takes just 1.25% of a ten-times grid. So what if ₹100 crore per kilometre tunnel borers mine bedrock beneath cities? One 12.5-metre basalt bore yields 0.27 million tonnes of net aggregate per kilometre — cutting ₹9.6 crore per bore. Linear tunnels cover only 0.8 to 1.6% nationally, yet inside hard-rock cities, tunnels plus storage caverns beat 40-tonne electric trucks past 58.5 kilometres. On deep Ganga alluvium, electric unit rail past 70 kilometres carries the boom.”" }),
    ]));

    if (STATE.lit && STATE.lit.papers) {
      const rows = STATE.lit.papers.map((p) => el("tr", null, [
        el("td", { class: "mono", style: "font-size:11px;", text: p.topic }),
        el("td", null, [el("a", { href: p.url, target: "_blank", rel: "noopener", text: p.title }), el("div", { style: "font-size:11.5px;color:var(--muted);", text: `${p.authors} · ${p.journal} (${p.year || "n.d."})` })]),
        el("td", { class: "num", text: String(p.citations || 0) }),
        el("td", { class: "mono", style: "font-size:11px;", text: p.doi }),
      ]));
      app.appendChild(el("div", { class: "card mt-20" }, [
        el("h3", { text: `Live DOI-Verified Literature (${STATE.lit.count} papers · ${STATE.lit.source})` }),
        el("div", { class: "tbl-wrap" }, el("table", null, [
          el("thead", null, el("tr", null, ["Topic", "Title & Citation", "Cites", "DOI"].map((s, i) => el("th", { class: i === 2 ? "num" : "", text: s })))),
          el("tbody", null, rows),
        ])),
      ]));
    }
  }

  const ROUTES = {
    overview: renderOverview,
    scale: renderScale,
    tbm: renderTbm,
    transport: renderTransport,
    cities: renderCities,
    studio3d: renderStudio,
    simulator: renderSimulator,
    paper: renderPaper,
  };

  function route() {
    stopTimers();
    const raw = (location.hash || "#overview").replace(/^#/, "");
    const tab = ROUTES[raw] ? raw : "overview";
    document.querySelectorAll("#main-tabs a").forEach((a) => a.classList.toggle("active", a.dataset.tab === tab));
    const app = document.getElementById("app");
    app.textContent = "";
    ROUTES[tab](app);
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  async function init() {
    const lbClose = document.getElementById("lightbox-close");
    const lb = document.getElementById("lightbox");
    lbClose.addEventListener("click", () => { lb.hidden = true; });
    lb.addEventListener("click", (e) => { if (e.target === lb) lb.hidden = true; });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") lb.hidden = true; });

    const [summary, scenarios, lit, renders] = await Promise.all([
      fetch("data/summary.json").then((r) => r.json()),
      fetch("data/scenarios.json").then((r) => r.json()),
      fetch("data/literature.json").then((r) => r.json()),
      fetch("assets/renders/renders_meta.json").then((r) => r.json()).catch(() => null),
    ]);
    STATE.summary = summary;
    STATE.scenarios = scenarios;
    STATE.lit = lit;
    STATE.renders = renders;
    window.addEventListener("hashchange", route);
    route();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
