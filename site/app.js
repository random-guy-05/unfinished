const $ = (id) => document.getElementById(id);
const esc = (s) =>
  String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
const table = (head, rows) =>
  "<table><thead><tr>" +
  head.map((h) => "<th>" + esc(h) + "</th>").join("") +
  "</tr></thead><tbody>" +
  rows
    .map(
      (row) =>
        "<tr>" + row.map((v) => "<td>" + esc(v) + "</td>").join("") + "</tr>",
    )
    .join("") +
  "</tbody></table>";
function render(D) {
  const A = D.af,
    cohorts = ["ellinor", "carebank", "periheart"],
    names = ["Ellinor", "CAREBANK", "PERIHEART"];
  function draw(k) {
    const P =
      A.spatial.maps[
        k ? "Right atrium · HCAHeartST10238251" : "Remodeled right atrium · 9A"
      ];
    const [x, y] = [0, 1].map((i) => Math.min(...P.map((p) => p[i])));
    const [w, h] = [0, 1].map(
      (i) => Math.max(...P.map((p) => p[i])) - [x, y][i],
    );
    const r =
      Math.min(
        ...P.slice(1).map((p) => Math.hypot(p[0] - P[0][0], p[1] - P[0][1])),
      ) * 0.46;
    const circle = ([a, b, z, n], i) =>
      `<circle cx="${a}" cy="${b}" r="${r}" fill="#e5e7e6"/><circle data-i="${i}" cx="${a}" cy="${b}" r="${r}" fill="#df5424" opacity="${Math.min(1, Math.max(0, (z + 0.3) / 2.5))}"/>${n > 0 ? `<circle cx="${a}" cy="${b}" r="${r * 0.6}" class="rna" fill="#24203b"/>` : ""}`;
    const title = k ? "Healthy right atrium" : "Remodeled right atrium";
    const count = P.filter((p) => p[3] > 0).length;
    const panel = document.createElement("div");
    panel.innerHTML = `<h3>${title}</h3><svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${title}, ${count} spots positive for NLRP3" viewBox="${x - r * 2} ${y - r * 2} ${w + r * 4} ${h + r * 4}">${P.map(circle).join("")}</svg><strong>${count} of ${P.length.toLocaleString("en-US")} spots positive</strong><div>${k ? "Heart Cell Atlas, HCAHeartST10238251" : "GSE331446, section 9A"}</div>`;
    $("map").append(panel);
    const reset = () =>
      ($("probe").textContent =
        "Select a spot on either section to inspect its measurements.");
    reset();
    panel.onpointerleave = reset;
    panel.onpointermove = panel.onclick = (e) => {
      const p = P[e.target.dataset.i];
      if (p)
        $("probe").textContent =
          title +
          "  /  Macrophage score " +
          p[2].toFixed(2) +
          " SD  /  NLRP3 count " +
          p[3];
    };
  }
  draw(1);
  draw(0);
  function layers(e) {
    const other = $(e.target.id === "sensor" ? "immune" : "sensor");
    if (!e.target.checked) other.checked = true;
    $("map").classList.toggle("noImmune", !$("immune").checked);
    $("map").classList.toggle("noSensor", !$("sensor").checked);
  }
  $("immune").onchange = $("sensor").onchange = layers;

  const shares = cohorts.map((c, i) => {
    const m = A.share[c].Macrophage,
      h = A.share[c].Cardiomyocyte;
    return [
      names[i],
      A.n[c].donors,
      ...[m, h, 100 - m - h].map((v) => v.toFixed(1)),
    ];
  });
  $("bars").innerHTML =
    '<div class="legend"><span>Macrophages</span><span>Heart muscle</span><span>Other cells</span></div>' +
    shares
      .map(
        ([name, n, m, h, o]) =>
          `<div class="series"><b>${name}</b> · ${n} donors<div class="stack" role="img" aria-label="Macrophages ${m}%, heart muscle ${h}%, other cells ${o}%"><span style="width:${m}%">${m}%</span><span style="width:${h}%"></span><span style="width:${o}%">${o}%</span><em style="left:${Number(m) + h / 2}%">${h}%</em></div></div>`,
      )
      .join("");
  $("numbers").innerHTML = table(
    ["Study", "Donors", "Macrophages", "Muscle", "Other"],
    shares.map((r) => r.map((v, i) => (i > 1 ? v + "%" : v))),
  );
  $("csv").href =
    "data:text/csv;charset=utf-8," +
    encodeURIComponent(
      [
        "Study,Donors,Macrophages (%),Heart muscle (%),Other cells (%)",
        ...shares.map((r) => r.join(",")),
      ].join("\r\n"),
    );
  for (const id of ["plot", "tabular"])
    $(id).onclick = () => {
      $("bars").hidden = id !== "plot";
      $("numbers").hidden = id === "plot";
      for (const key of ["plot", "tabular"])
        $(key).setAttribute("aria-pressed", key === id);
    };
  $("ratios").innerHTML = table(
    ["Median ratio", "NLRP3", "GSDMD"],
    cohorts.map((c, i) => [
      names[i],
      ...["NLRP3", "GSDMD"].map(
        (g) => A.amb[c].Cardiomyocyte.tests[g].fold_over_ambient + "×",
      ),
    ]),
  );
  const genes = ["NLRP3", "IL1B", "PYCARD", "CASP1", "GSDMD", "IL18"],
    vals = A.xs.flatMap((d) => genes.map((g) => d[g])).filter(Number.isFinite),
    lo = Math.floor(Math.min(...vals)),
    hi = Math.ceil(Math.max(...vals)),
    pos = (v) => (100 * (v - lo)) / (hi - lo);
  $("dots").innerHTML =
    genes
      .map(
        (g) =>
          g +
          `<div class="track"><em style="left:${pos(0)}%"></em>` +
          A.xs
            .filter((d) => Number.isFinite(d[g]))
            .map(
              (d, i) =>
                `<span title="${d.a} ${(10 ** d[g]).toPrecision(3)}×" style="left:${pos(d[g])}%;top:${(i % 5) * 4}px"></span>`,
            )
            .join("") +
          "</div>",
      )
      .join("") + `Range: 10^${lo} to 10^${hi} × background`;
  $("tests").innerHTML = table(
    ["Cell type", "Gene", "Adjusted p"],
    A.tests.map((t) => [t.ct, t.gene, t.p_bh]),
  );
  $("section-results").innerHTML =
    "<h3>NLRP3 per 1 SD increase in marker signal</h3>" +
    table(
      ["Section", "Macrophage", "Muscle"],
      A.spatial.sections.map((s, i) => [
        (s.set.startsWith("Healthy") ? "Healthy " : "Remodeled ") + (i + 1),
        s.rr.Macrophage.rr + "×",
        s.rr["Heart muscle"].rr + "×",
      ]),
    ) +
    "<aside>1× means no association. SD means standard deviation.</aside>";
  let limit = 20,
    G = [];
  function search() {
    const q = $("q").value.toLowerCase().trim(),
      f = $("filter").selectedIndex;
    const rows = (f === 4 ? G : D.orphans).filter(
      (g) =>
        (!f || f === 4 || g.can === ["", "Yes", "Partly", "No"][f]) &&
        (g.code + g.id + " " + g.org + " " + g.title).toLowerCase().includes(q),
    );
    $("list").innerHTML = rows
      .slice(0, limit)
      .map(
        (g) =>
          `<details><summary><span class="num">${esc(g.code + g.id)}</span>${esc(g.title)}</summary><p>${esc(g.org)}</p>${g.can ? `<p><b>${esc({ Yes: "Public data available", Partly: "Partly feasible", No: "Needs other resources" }[g.can])}.</b> ${esc(g.id === "HL168956" ? "We compared NLRP3 RNA across cell types and AF groups." : g.why)}</p>` : `<p>Linked papers: ${g.pmid ?? "unknown"}. GEO records: ${g.geo ?? "unknown"}. Remaining funds: ${g.left == null ? "unknown" : "$" + Math.round(g.left).toLocaleString("en-US")}.</p>`}</details>`,
      )
      .join("");
    $("count").textContent =
      rows.length === 1
        ? "1 matching award"
        : rows.length
          ? "Showing " +
            Math.min(limit, rows.length) +
            " of " +
            rows.length +
            " awards"
          : "No matching awards. Try another name or filter.";
    $("more").hidden = rows.length <= limit;
  }
  $("filter").onchange = $("q").oninput = () => {
    limit = 20;
    search();
  };
  $("more").onclick = () => {
    limit += 20;
    search();
  };
  search();
  load("grants.json")
    .then((g) => {
      G = g;
      search();
    })
    .catch(() => {
      $("filter").options[4].disabled = true;
    });
}
async function load(file) {
  const r = await fetch(file);
  if (!r.ok) throw Error(file);
  return r.json();
}
function route() {
  const dir = location.hash === "#grants";
  $("grants").hidden = !dir;
  $("study").hidden = dir;
  document
    .querySelectorAll("[data-view]")
    .forEach((a) =>
      a.setAttribute(
        "aria-current",
        a.dataset.view === (dir ? "grants" : "study") ? "page" : "false",
      ),
    );
  const target = $(location.hash.slice(1));
  if (target && target.matches(".paper section")) target.scrollIntoView();
  else window.scrollTo(0, 0);
}
window.addEventListener("hashchange", route);
route();
load("data.json")
  .then(render)
  .catch((e) => {
    $("map").textContent = "Could not load study data. Please reload the page.";
    console.error(e);
  });
