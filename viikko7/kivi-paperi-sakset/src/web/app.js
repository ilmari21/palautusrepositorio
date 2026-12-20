const pelimuodot = {
  a: "Kaksinpeli",
  b: "Helppo tekoäly",
  c: "Haastava tekoäly",
};

const siirrot = {
  k: "Kivi 🪨",
  p: "Paperi 📄",
  s: "Sakset ✂️",
};

const aloitusruutu = document.querySelector("#setup-screen");
const peliruutu = document.querySelector("#game-screen");
const aloituslomake = document.querySelector("#start-form");
const aloitusvirhe = document.querySelector("#setup-error");
const pelivirhe = document.querySelector("#game-error");
const vuoroteksti = document.querySelector("#turn-prompt");
const tulosruutu = document.querySelector("#round-result");
const siirtonapit = [...document.querySelectorAll("[data-move]")];

let pelitunnus = null;
let pelimuoto = null;
let pyyntoKaynnissa = false;

async function pyyda(url, data, method = "POST") {
  const vastaus = await fetch(url, {
    method,
    headers: data ? { "Content-Type": "application/json" } : {},
    body: data ? JSON.stringify(data) : undefined,
  });
  const tulos = await vastaus.json();

  if (!vastaus.ok) {
    throw new Error(tulos.error || "Pyyntö epäonnistui.");
  }

  return tulos;
}

function naytaVirhe(elementti, viesti) {
  elementti.textContent = viesti;
  elementti.hidden = false;
}

function paivitaNapit(disabled) {
  siirtonapit.forEach((nappi) => {
    nappi.disabled = disabled;
  });
}

function asetaPelinakyma(mode) {
  document.querySelector("#mode-label").textContent = pelimuodot[mode];
  document.querySelector("#first-player-label").textContent =
    mode === "a" ? "Pelaaja 1" : "Sinä";
  document.querySelector("#second-player-label").textContent =
    mode === "a" ? "Pelaaja 2" : "Tietokone";
  document.querySelector("#first-score").textContent = "0";
  document.querySelector("#second-score").textContent = "0";
  document.querySelector("#draw-score").textContent = "0";
  vuoroteksti.textContent =
    mode === "a" ? "Pelaaja 1, valitse siirtosi." : "Valitse siirtosi.";
  tulosruutu.hidden = true;
  pelivirhe.hidden = true;
}

aloituslomake.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (pyyntoKaynnissa) return;

  aloitusvirhe.hidden = true;
  pyyntoKaynnissa = true;
  const mode = new FormData(aloituslomake).get("mode");

  try {
    const peli = await pyyda("/api/games", { mode });
    pelitunnus = peli.gameId;
    pelimuoto = mode;
    asetaPelinakyma(mode);
    aloitusruutu.hidden = true;
    peliruutu.hidden = false;
  } catch (error) {
    naytaVirhe(aloitusvirhe, error.message);
  } finally {
    pyyntoKaynnissa = false;
  }
});

document.querySelector("#move-buttons").addEventListener("click", async (event) => {
  const nappi = event.target.closest("[data-move]");
  if (!nappi || !pelitunnus || pyyntoKaynnissa) return;

  pelivirhe.hidden = true;
  pyyntoKaynnissa = true;
  paivitaNapit(true);

  try {
    const tulos = await pyyda(`/api/games/${pelitunnus}/move`, {
      move: nappi.dataset.move,
    });

    if (tulos.status === "waiting-for-second-player") {
      vuoroteksti.textContent = "Pelaaja 2, valitse siirtosi.";
      tulosruutu.hidden = true;
      return;
    }

    naytaKierrostulos(tulos);
  } catch (error) {
    naytaVirhe(pelivirhe, error.message);
  } finally {
    pyyntoKaynnissa = false;
    paivitaNapit(false);
  }
});

function naytaKierrostulos(tulos) {
  document.querySelector("#first-score").textContent = tulos.score.first;
  document.querySelector("#second-score").textContent = tulos.score.second;
  document.querySelector("#draw-score").textContent = tulos.score.draws;

  const firstName = pelimuoto === "a" ? "Pelaaja 1" : "Sinä";
  const secondName = pelimuoto === "a" ? "Pelaaja 2" : "Tietokone";
  const roundWinner =
    tulos.winner === "draw"
      ? "Tasapeli"
      : tulos.winner === "first"
        ? (pelimuoto === "a" ? `${firstName} voittaa kierroksen` : "Voitit kierroksen")
        : `${secondName} voittaa kierroksen`;

  tulosruutu.replaceChildren();
  const voittaja = document.createElement("strong");
  voittaja.textContent = roundWinner;
  const siirrotTeksti = document.createElement("span");
  siirrotTeksti.textContent =
    `${firstName}: ${siirrot[tulos.firstMove]} · ${secondName}: ${siirrot[tulos.secondMove]}`;
  tulosruutu.append(voittaja, siirrotTeksti);
  tulosruutu.hidden = false;
  vuoroteksti.textContent =
    pelimuoto === "a" ? "Pelaaja 1, valitse seuraava siirto." : "Valitse seuraava siirtosi.";
}

document.querySelector("#new-game").addEventListener("click", async () => {
  if (pyyntoKaynnissa) return;

  const vanhaPelitunnus = pelitunnus;
  pelitunnus = null;
  pelimuoto = null;
  peliruutu.hidden = true;
  aloitusruutu.hidden = false;
  pelivirhe.hidden = true;

  if (vanhaPelitunnus) {
    try {
      await pyyda(`/api/games/${vanhaPelitunnus}`, null, "DELETE");
    } catch (error) {
      naytaVirhe(aloitusvirhe, error.message);
    }
  }
});
