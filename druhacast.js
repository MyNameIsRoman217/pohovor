//Spusti ked sa HTML vsetky tagy precitaju / naparsuje 
document.addEventListener("DOMContentLoaded", () => {
  "use strict";

  const API_SEARCH = "/search";
  const PAGE_SIZE = 10;

  let lastResults = [];

  const searchForm = document.getElementById("searchForm");
  const dotaz = document.getElementById("dotaz");
  const vysledky = document.getElementById("vysledky");
  const exportBar = document.getElementById("exportBar");
  const exportBtn = document.getElementById("exportJsonl"); 

  // ak nieco z tohoto nie je nema zmysel ist dalej
  if (!searchForm || !dotaz || !vysledky) {
    console.error("chyba dotaz searchForm alebo vysledky");
    return;
  } 

  //zakryje a odkryje gombik na json stiahnutie
  function setExportEnabled(enabled) {
    if (exportBar) exportBar.style.display = enabled ? "block" : "none";
    if (exportBtn) {
      exportBtn.disabled = !enabled;
      exportBtn.title = enabled ? "Download JSON" : "Sorry, no results";
    }
  }

  //vypis
  function showMessage(text) {
    vysledky.textContent = text;
  }

  //vycistime vysledky a dame im poradove cislo aby vyslo vo vysledky pekny outcome
  function renderResults(items) {
    vysledky.innerHTML = "";
    items.forEach((it, i) => {
      const card = document.createElement("div");
      card.className = "card";

      const order = document.createElement("div");
      order.className = "idx";
      order.textContent = `#${i + 1}`;

      const a = document.createElement("a");
      a.href = it.link;
      a.target = "_blank";
      a.rel = "noopener noreferrer";

     
      const strong = document.createElement("strong");
      strong.textContent = it.title;
      a.appendChild(strong);

      const link = document.createElement("div");
      link.className = "small";
      link.textContent = it.link;

      card.appendChild(order);
      card.appendChild(a);
      card.appendChild(link);

      if (it.snippet) {
        const snip = document.createElement("div");
        snip.textContent = it.snippet;
        card.appendChild(snip);
      }

      vysledky.appendChild(card);
    });
  }

  //posklada url a caka na odpoved
  async function searchApi(query, count = PAGE_SIZE) {
    const url = `${API_SEARCH}?q=${encodeURIComponent(query)}&count=${count}`;
    const r = await fetch(url);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const ct = r.headers.get("content-type") || "";
    return ct.includes("application/json") ? r.json() : JSON.parse(await r.text());
  }

  //reaguje na to ze sa klikne hladat button
  async function onSubmit(e) {
    e.preventDefault();

    const q = (dotaz.value || "").trim();
    if (!q) {
      showMessage("Enter your query.");
      setExportEnabled(false);
      return;
    }

    showMessage("Processing...");
    setExportEnabled(false);

    try {
      const data = await searchApi(q, PAGE_SIZE);
      lastResults = data?.results ?? [];

      if (!lastResults.length) {
        showMessage("Sorry, no results");
        return;
      }

      renderResults(lastResults);
      setExportEnabled(true);
    } catch (err) {
      console.error("Fetch fail:", err);
      showMessage("Error: " + (err?.message || err));
      setExportEnabled(false);
    }
  }

  //da do jsonu veci z lastresults pola
  function onExportClick() {
    if (!lastResults.length) return;

    const blob = new Blob([JSON.stringify(lastResults, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "google-vysledky.json";
    document.body.appendChild(a);
    a.click();
    a.remove();

    URL.revokeObjectURL(url);
  }
  //na staret nenie co exportovat tak sa vypne
  setExportEnabled(false);
  searchForm.addEventListener("submit", onSubmit);
  if (exportBtn) exportBtn.addEventListener("click", onExportClick);
});
