const root = document.documentElement;
root.classList.add("js");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const search = document.getElementById("command-search");
const groups = [...document.querySelectorAll(".comandos-grupo")];
const categories = [...document.querySelectorAll("[data-categoria]")];
const cards = [...document.querySelectorAll("[data-comando]")];
const status = document.getElementById("search-status");
const emptyState = document.getElementById("empty-state");
let activeCategory = categories[0].dataset.categoria;
const normalize = (text) =>
  text
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
const groupLabels = new Map(
  categories.map((button) => [
    button.dataset.categoria,
    button.querySelector("span").textContent,
  ]),
);
const searchIndex = new Map(
  cards.map((card) => [
    card,
    normalize(
      `${card.textContent} ${groupLabels.get(card.closest(".comandos-grupo").id)}`,
    ),
  ]),
);

function renderCommands(animate = true) {
  const query = normalize(search.value);
  let total = 0;
  groups.forEach((group) => {
    let matches = 0;
    group.querySelectorAll("[data-comando]").forEach((card) => {
      const visible = query
        ? searchIndex.get(card).includes(query)
        : group.id === activeCategory;
      card.hidden = !visible;
      if (visible) matches += 1;
    });
    group.hidden = matches === 0;
    total += matches;
  });
  categories.forEach((button) => {
    const group = document.getElementById(button.dataset.categoria);
    button.setAttribute("aria-expanded", String(!group.hidden));
  });
  emptyState.hidden = total > 0;
  const quantity = `${total} ${total === 1 ? "comando" : "comandos"}`;
  status.textContent = query
    ? `${quantity} ${total === 1 ? "encontrado" : "encontrados"} para “${search.value.trim()}”`
    : `${quantity} em ${groupLabels.get(activeCategory)}`;
  if (animate && !reducedMotion.matches) {
    const results = document.getElementById("command-results");
    results.getAnimations().forEach((animation) => animation.cancel());
    results.animate(
      [
        { opacity: 0.4, transform: "translateY(8px)" },
        { opacity: 1, transform: "translateY(0)" },
      ],
      { duration: 240, easing: "ease-out" },
    );
  }
}

categories.forEach((button) => {
  const count = document
    .getElementById(button.dataset.categoria)
    .querySelectorAll("[data-comando]").length;
  const counter = button.querySelector(".category-count");
  counter.textContent = count;
  counter.setAttribute(
    "aria-label",
    `${count} ${count === 1 ? "comando" : "comandos"}`,
  );
  button.addEventListener("click", () => {
    activeCategory = button.dataset.categoria;
    search.value = "";
    renderCommands();
  });
});
search.addEventListener("input", () => renderCommands());
document.getElementById("reset-search").addEventListener("click", () => {
  search.value = "";
  renderCommands();
  search.focus();
});
renderCommands(false);

const menuToggle = document.querySelector(".menu-toggle");
const navLinks = document.getElementById("nav-links");
function setMenu(open) {
  navLinks.classList.toggle("is-open", open);
  menuToggle.setAttribute("aria-expanded", String(open));
  menuToggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
}
menuToggle.addEventListener("click", () =>
  setMenu(menuToggle.getAttribute("aria-expanded") !== "true"),
);
navLinks.addEventListener("click", (event) => {
  if (event.target.closest("a")) setMenu(false);
});
document.addEventListener("click", (event) => {
  if (!event.target.closest(".site-header")) setMenu(false);
});
document.addEventListener("keydown", (event) => {
  const editing = event.target.closest(
    "input, textarea, select, [contenteditable='true']",
  );
  if (
    event.key === "/" &&
    !editing &&
    !event.ctrlKey &&
    !event.metaKey &&
    !event.altKey
  ) {
    event.preventDefault();
    search.focus();
    search.scrollIntoView({
      block: "center",
      behavior: reducedMotion.matches ? "auto" : "smooth",
    });
  }
  if (
    event.key === "Escape" &&
    menuToggle.getAttribute("aria-expanded") === "true"
  ) {
    setMenu(false);
    menuToggle.focus();
  }
});

const toast = document.getElementById("toast");
let toastTimer;
function showToast(message) {
  clearTimeout(toastTimer);
  toast.textContent = message;
  toast.classList.add("is-visible");
  toastTimer = setTimeout(() => toast.classList.remove("is-visible"), 3000);
}
document.querySelectorAll("[data-copy]").forEach((button) => {
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(button.dataset.copy);
      showToast("Comando copiado. Agora é só levar pro Discord!");
    } catch {
      showToast(
        "Não foi possível copiar. Você pode selecionar o exemplo acima.",
      );
    }
  });
});

const demoResponse = document.getElementById("demo-response");
function burst(symbol) {
  if (reducedMotion.matches) return;
  const stage = document.querySelector(".hero-art");
  for (let i = 0; i < 7; i += 1) {
    const particle = document.createElement("span");
    particle.className = "burst-particle";
    particle.textContent = symbol;
    particle.setAttribute("aria-hidden", "true");
    const angle = (i / 7) * Math.PI * 2;
    particle.style.setProperty("--tx", `${Math.cos(angle) * 150}px`);
    particle.style.setProperty("--ty", `${Math.sin(angle) * 120 - 65}px`);
    particle.style.setProperty("--rotate", `${i * 38}deg`);
    stage.append(particle);
    particle.addEventListener("animationend", () => particle.remove(), {
      once: true,
    });
    setTimeout(() => particle.remove(), 1200);
  }
}
document.querySelectorAll("[data-demo]").forEach((button) => {
  button.addEventListener("click", () => {
    const hug = button.dataset.demo === "abracar";
    const roll = Math.floor(Math.random() * 6) + 1;
    demoResponse.textContent = hug
      ? "Temporada de Abraços!\nUm abraço apertado do Jotchua pra você. ♡"
      : `Eu lancei um dado 1d6 🎲\nLançamento 1: ${roll}.`;
    if (!reducedMotion.matches) {
      demoResponse.getAnimations().forEach((animation) => animation.cancel());
      demoResponse.animate(
        [
          { opacity: 0, transform: "translateY(5px)" },
          { opacity: 1, transform: "translateY(0)" },
        ],
        { duration: 230 },
      );
    }
    burst(hug ? "♡" : "✦");
  });
});

const header = document.querySelector(".site-header");
const progress = document.querySelector(".scroll-progress");
let scrollPending = false;
function updateScroll() {
  const range = root.scrollHeight - innerHeight;
  progress.style.transform = `scaleX(${range > 0 ? Math.min(1, Math.max(0, scrollY / range)) : 0})`;
  header.classList.toggle("is-scrolled", scrollY > 10);
  scrollPending = false;
}
addEventListener(
  "scroll",
  () => {
    if (!scrollPending) {
      scrollPending = true;
      requestAnimationFrame(updateScroll);
    }
  },
  { passive: true },
);
addEventListener("resize", updateScroll);
updateScroll();

if ("IntersectionObserver" in window) {
  if (!reducedMotion.matches) {
    root.classList.add("motion-ready");
    const reveals = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 },
    );
    document
      .querySelectorAll("[data-reveal]")
      .forEach((element) => reveals.observe(element));
  }
  const sections = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          navLinks.querySelectorAll("a").forEach((link) => {
            const current = link.hash === `#${entry.target.id}`;
            link.classList.toggle("is-current", current);
            if (current) link.setAttribute("aria-current", "location");
            else link.removeAttribute("aria-current");
          });
        }
      });
    },
    { rootMargin: "-15% 0px -50% 0px", threshold: 0 },
  );
  document
    .querySelectorAll("#comandos, #como-usar, #contribuintes")
    .forEach((section) => sections.observe(section));
}

document.getElementById("current-year").textContent = new Date().getFullYear();
// Mantém os links antigos da documentação úteis após a troca de seção.
if (location.hash === "#equipe") location.replace("#contribuintes");
