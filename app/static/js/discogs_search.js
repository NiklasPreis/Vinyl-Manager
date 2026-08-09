(function () {
  const queryInput = document.getElementById("discogs-query");
  const searchBtn = document.getElementById("discogs-search-btn");
  const resultsBox = document.getElementById("discogs-results");

  if (!queryInput || !searchBtn || !resultsBox) return;

  async function runSearch() {
    const q = queryInput.value.trim();
    if (!q) return;

    resultsBox.textContent = "Suche läuft…";

    try {
      const res = await fetch(`/api/discogs/search?q=${encodeURIComponent(q)}`);
      const data = await res.json();

      if (!res.ok) {
        resultsBox.textContent = data.error || "Suche fehlgeschlagen.";
        return;
      }

      if (!data.results || data.results.length === 0) {
        resultsBox.textContent = "Keine Treffer gefunden.";
        return;
      }

      resultsBox.innerHTML = "";
      data.results.forEach((item) => {
        const el = document.createElement("button");
        el.type = "button";
        el.className = "discogs-result-item";
        el.innerHTML = `
          ${item.thumb ? `<img src="${item.thumb}" alt="">` : '<div class="discogs-thumb-placeholder">🎵</div>'}
          <span>${item.title}${item.year ? ` (${item.year})` : ""}</span>
        `;
        el.addEventListener("click", () => selectRelease(item.discogs_id));
        resultsBox.appendChild(el);
      });
    } catch (err) {
      resultsBox.textContent = "Fehler bei der Suche: " + err;
    }
  }

  async function selectRelease(discogsId) {
    resultsBox.textContent = "Details werden geladen…";
    try {
      const res = await fetch(`/api/discogs/release/${discogsId}`);
      const data = await res.json();

      if (!res.ok) {
        resultsBox.textContent = data.error || "Details konnten nicht geladen werden.";
        return;
      }

      const setValue = (id, value) => {
        const field = document.getElementById(id);
        if (field && value !== undefined && value !== null) field.value = value;
      };

      setValue("field-artist", data.artist);
      setValue("field-title", data.title);
      setValue("field-year", data.year);
      setValue("field-format", data.format);
      setValue("field-genre", data.genre);
      setValue("field-style", data.style);
      setValue("field-label", data.label);
      setValue("field-catalog_number", data.catalog_number);
      setValue("field-cover_url", data.cover_url);
      setValue("field-tracklist", data.tracklist);
      setValue("field-discogs_id", data.discogs_id);

      resultsBox.textContent = "Formular wurde befüllt – bitte prüfen und speichern.";
    } catch (err) {
      resultsBox.textContent = "Fehler beim Laden der Details: " + err;
    }
  }

  searchBtn.addEventListener("click", runSearch);
  queryInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      runSearch();
    }
  });
})();
