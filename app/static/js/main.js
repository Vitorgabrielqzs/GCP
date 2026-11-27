// main.js
// Pouco JavaScript: o site funciona sem ele. Aqui só ficam dois "extras".
// Fica num arquivo separado (e não dentro do HTML) porque a política de
// segurança (CSP) do site bloqueia scripts escritos direto na página.

// --- 1. Faixa de categorias encolhe ao rolar a página ---
// IntersectionObserver avisa quando um elemento entra ou sai da tela.
// Observamos o "sentinela" (um div de 1px logo acima da faixa):
// quando ele sai da tela, a faixa já está grudada no topo -> encolhe.
const sentinel = document.querySelector(".category-sentinel");
const categoryBar = document.querySelector(".category-bar");

if (sentinel && categoryBar) {
  const observer = new IntersectionObserver(([entry]) => {
    categoryBar.classList.toggle("is-compact", !entry.isIntersecting);
  });
  observer.observe(sentinel);
}

// --- 2. Pergunta "tem certeza?" antes de apagar ---
// Todo <form data-confirm="..."> mostra a pergunta antes de enviar.
// Se a pessoa clicar em "Cancelar", preventDefault() impede o envio.
document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!window.confirm(form.dataset.confirm)) {
      event.preventDefault();
    }
  });
});
