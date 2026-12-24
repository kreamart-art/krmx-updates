// krmxaudio.artnomad.nl, the front page and every product page

// filter on the front page
const grid = document.getElementById("grid");
document.querySelectorAll(".filters button").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".filters button").forEach(x => x.setAttribute("aria-pressed", x === b));
  const f = b.dataset.f;
  grid.querySelectorAll(".card").forEach(c => { c.hidden = f !== "all" && c.dataset.kind !== f; c.classList.add("in"); });
}));

// versions and the installer come from the manifest CONNECT itself reads
fetch("/connect/manifest-2.json", { cache: "no-cache" }).then(r => r.json()).then(m => {
  for (const r of m.releases) {
    if (r.productId === "connect") {
      const url = "https://github.com/kreamart-art/krmx-updates/releases/download/connect-" + r.version + "/KRMX-CONNECT-" + r.version + "-Installer.dmg";
      document.querySelectorAll("a.dl").forEach(a => a.href = url);
      document.querySelectorAll(".ver").forEach(s => s.textContent = "Versie " + r.version);
    }
    document.querySelectorAll('[data-v="' + r.productId + '"]').forEach(v => v.textContent = r.version);
  }
}).catch(() => {});

// header turns solid after the hero starts to scroll
const header = document.querySelector("header");
const onScroll = () => header.classList.toggle("solid", scrollY > 40);
addEventListener("scroll", onScroll, { passive: true }); onScroll();

// reveals and the window tilting upright
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }),
                                    { rootMargin: "0px 0px -8% 0px" });
document.querySelectorAll(".reveal, #stage").forEach(el => io.observe(el));
