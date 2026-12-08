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
