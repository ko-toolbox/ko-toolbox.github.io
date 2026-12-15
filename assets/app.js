// Catalogue filter: category chips + text search. The page works without it.
(() => {
  const input = document.querySelector(".search input");
  const chips = [...document.querySelectorAll(".chip")];
  const cards = [...document.querySelectorAll(".card")];
  const count = document.querySelector(".count");
  const empty = document.querySelector(".empty");
  if (!input || !cards.length) return;
  let cat = "all";

  const fold = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const index = cards.map((c) => fold(c.dataset.search || ""));

  function apply() {
    const terms = fold(input.value).split(/\s+/).filter(Boolean);
    let shown = 0;
    cards.forEach((card, i) => {
      const ok = (cat === "all" || card.dataset.cat === cat) && terms.every((t) => index[i].includes(t));
      card.hidden = !ok;
      if (ok) shown++;
    });
    count.textContent = count.dataset.template.replace("{n}", shown);
    empty.hidden = shown !== 0;
  }

  chips.forEach((chip) =>
    chip.addEventListener("click", () => {
      cat = chip.dataset.filter;
      chips.forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
      apply();
    })
  );
  input.addEventListener("input", apply);
})();
