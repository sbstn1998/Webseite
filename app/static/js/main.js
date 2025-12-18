/**
 * Parking Space Detection - Frontend Logic
 * Holt die aktuellen Zahlen vom Python-Backend und aktualisiert die Anzeige.
 */
document.addEventListener("DOMContentLoaded", function () {
  console.log("Parking System UI gestartet...");

  const API_URL = "/api/stats";
  const REFRESH_RATE_MS = 1000; // ✅ Klarer Name

  // UI-Elemente
  const elements = {
    total: document.querySelector('[data-kpi="total"]'),
    available: document.querySelector('[data-kpi="available"]'),
    occupied: document.querySelector('[data-kpi="occupied"]'),
    lastUpdate: document.querySelector('[data-kpi="updated"]'),
    statusDot: document.querySelector(".status-dot"),
  };

  /**
   * Hauptfunktion: Daten laden und Anzeige updaten
   */
  async function updateDashboard() {
    try {
      // 1. Daten vom Server holen
      const response = await fetch(API_URL);

      if (!response.ok) {
        throw new Error(`HTTP Fehler! Status: ${response.status}`);
      }

      // 2. JSON-Daten auslesen
      const data = await response.json();

      // 3. Prüfen ob Daten gültig sind
      if (
        typeof data.total_spaces !== "number" ||
        typeof data.occupied_spaces !== "number" ||
        typeof data.free_spaces !== "number"
      ) {
        throw new Error("Ungültige Daten vom Server");
      }

      // 4. Werte setzen
      if (elements.total) {
        elements.total.innerText = data.total_spaces;
      }
      if (elements.occupied) {
        elements.occupied.innerText = data.occupied_spaces;
      }
      if (elements.available) {
        elements.available.innerText = data.free_spaces;
      }

      // 5. Zeitstempel aktualisieren
      const now = new Date();
      if (elements.lastUpdate) {
        elements.lastUpdate.innerText = now.toLocaleTimeString("de-DE");
      }

      // 6. Status-Indikator grün blinken (alles OK)
      blinkStatus(true);
    } catch (error) {
      console.error("Fehler beim Laden der Parkdaten:", error);

      // Status-Indikator rot machen bei Fehler
      blinkStatus(false);

      // Fehlermeldung in UI anzeigen
      if (elements.total) elements.total.innerText = "ERR";
      if (elements.occupied) elements.occupied.innerText = "ERR";
      if (elements.available) elements.available.innerText = "ERR";
    }
  }

  /**
   * Hilfsfunktion: Lässt den Status-Punkt blinken
   * @param {boolean} isOk - true = Grün (OK), false = Rot (Fehler)
   */
  function blinkStatus(isOk) {
    if (!elements.statusDot) return;

    const color = isOk ? "var(--brand)" : "red";

    // Kurz heller machen (Blink-Effekt)
    elements.statusDot.style.backgroundColor = color;
    elements.statusDot.style.opacity = "0.5";

    setTimeout(() => {
      elements.statusDot.style.opacity = "1";
    }, 200);
  }

  // 1. Sofort einmal ausführen beim Laden der Seite
  updateDashboard();

  // 2. Danach alle X Millisekunden wiederholen
  setInterval(updateDashboard, REFRESH_RATE_MS);
});
