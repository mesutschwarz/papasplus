// Papas+ web sitesi: küçük yardımcılar (çerçeve yok, derleme yok)

// 1) Fotoğraf yuvaları: dosya henüz yüklenmediyse marka zeminini göster
document.querySelectorAll("img[data-foto]").forEach(function (img) {
  function bos() {
    var kutu = img.closest("figure");
    if (kutu) kutu.classList.add("bos");
  }
  img.addEventListener("error", bos);
  if (img.complete && img.naturalWidth === 0) bos();
});

// 2) Kapak fotoğrafı varsa göster, yoksa sade zemin kalsın
var kapak = document.querySelector("img[data-kapak]");
if (kapak) {
  function goster() { kapak.closest(".kapak").classList.add("fotolu"); }
  kapak.addEventListener("load", goster);
  kapak.addEventListener("error", function () { kapak.remove(); });
  if (kapak.complete) { kapak.naturalWidth > 0 ? goster() : kapak.remove(); }
}

// 3) Mobil menü
var ac = document.querySelector(".menu-ac");
var gezinti = document.getElementById("gezinti");
if (ac && gezinti) {
  ac.addEventListener("click", function () {
    var acik = gezinti.classList.toggle("acik");
    ac.setAttribute("aria-expanded", acik ? "true" : "false");
  });
  gezinti.querySelectorAll("a").forEach(function (a) {
    a.addEventListener("click", function () {
      gezinti.classList.remove("acik");
      ac.setAttribute("aria-expanded", "false");
    });
  });
}

// 4) Telif yılı
document.querySelectorAll("[data-yil]").forEach(function (el) {
  el.textContent = new Date().getFullYear();
});

// 5) Üst şerit: kaydırınca gölge, okuma ilerlemesi, aktif bölüm
var ust = document.querySelector(".ust");
var baglar = gezinti ? gezinti.querySelectorAll('a[href^="#"]') : [];
function kaydir() {
  var max = document.documentElement.scrollHeight - window.innerHeight;
  if (ust) {
    ust.classList.toggle("kaydi", window.scrollY > 10);
    ust.style.setProperty("--ilerleme", max > 0 ? Math.min(window.scrollY / max, 1) : 0);
  }
}
window.addEventListener("scroll", kaydir, { passive: true });
kaydir();

if ("IntersectionObserver" in window) {
  var bolumler = [];
  baglar.forEach(function (a) {
    var b = document.querySelector(a.getAttribute("href"));
    if (b) bolumler.push({ el: b, a: a });
  });
  var casus = new IntersectionObserver(function (kayitlar) {
    kayitlar.forEach(function (k) {
      if (!k.isIntersecting) return;
      baglar.forEach(function (a) { a.classList.remove("etkin"); });
      bolumler.forEach(function (b) { if (b.el === k.target) b.a.classList.add("etkin"); });
    });
  }, { rootMargin: "-45% 0px -50% 0px" });
  bolumler.forEach(function (b) { casus.observe(b.el); });
}

// 6) Kaydırınca beliren öğeler
if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  var gozcu = new IntersectionObserver(function (kayitlar) {
    kayitlar.forEach(function (k) {
      if (k.isIntersecting) {
        k.target.classList.add("gorundu");
        gozcu.unobserve(k.target);
      }
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });

  function belirt(liste, adim) {
    liste.forEach(function (el, i) {
      el.classList.add("belirt");
      el.style.setProperty("--gecikme", Math.min(i, 5) * adim + "s");
      gozcu.observe(el);
    });
  }
  document.querySelectorAll(".bolum").forEach(function (b) {
    belirt(b.querySelectorAll(":scope > .kap > .ust-baslik, :scope > .kap > h2, :scope > .kap > .iki-sutun > div"), 0.1);
    b.querySelectorAll(".kartlar, .menu-izgara").forEach(function (grup) {
      belirt(grup.querySelectorAll(":scope > .kart, :scope > .menu-grup"), 0.12);
    });
  });
}
