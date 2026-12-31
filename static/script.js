const $ = (id) => document.getElementById(id);
let currentProducts = [];

document.querySelectorAll(".tab").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab,.panel").forEach(el => el.classList.remove("active"));
    btn.classList.add("active");
    $(btn.dataset.tab).classList.add("active");
  });
});

async function api(url, options = {}) {
  const response = await fetch(url, {headers: {"Content-Type": "application/json"}, ...options});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}
function showMessage(id, text, bad=false) {
  const el = $(id); el.textContent = text; el.style.color = bad ? "#ad4d3f" : "#167a56";
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
}
async function loadProducts() {
  currentProducts = await api("/api/products");
  $("product-rows").innerHTML = currentProducts.map(p => `<tr><td>${p.id}</td><td><b>${escapeHtml(p.name)}</b></td><td>${Number(p.price).toLocaleString()}</td><td>${escapeHtml(p.manufacturer)}</td><td><button class="delete" data-delete="${p.id}">Delete</button></td></tr>`).join("");
  $("product-rows").querySelectorAll("[data-delete]").forEach(btn => btn.addEventListener("click", async () => {
    try { await api(`/api/products/${btn.dataset.delete}`, {method:"DELETE"}); await loadProducts(); await refreshXml(); showMessage("product-message","Product deleted."); }
    catch(e) { showMessage("product-message",e.message,true); }
  }));
  await refreshXml();
}
async function refreshXml() {
  const data = await api("/api/xml");
  $("generated-xml").textContent = data.xml;
  if (!$("validate-input").value.trim()) $("validate-input").value = data.xml;
}
$("product-form").addEventListener("submit", async e => {
  e.preventDefault();
  try {
    await api("/api/products", {method:"POST",body:JSON.stringify({name:$("p-name").value,price:$("p-price").value,manufacturer:$("p-maker").value})});
    e.target.reset(); await loadProducts(); showMessage("product-message","Product added and XML refreshed.");
  } catch(err) { showMessage("product-message",err.message,true); }
});
$("refresh-xml").addEventListener("click", refreshXml);

$("validate-btn").addEventListener("click", async () => {
  const result = await api("/api/validate", {method:"POST",body:JSON.stringify({xml:$("validate-input").value})});
  const box = $("validation-result");
  box.textContent = result.message;
  box.className = "result-box " + (result.valid ? "good" : "bad");
});
$("xml-json").addEventListener("click", async () => {
  try {
    const result = await api("/api/convert/xml-to-json", {method:"POST",body:JSON.stringify({xml:$("convert-input").value})});
    $("convert-output").textContent = result.output; showMessage("convert-message","XML parsed and converted to JSON.");
  } catch(e) { showMessage("convert-message",e.message,true); }
});
$("json-xml").addEventListener("click", async () => {
  try {
    const result = await api("/api/convert/json-to-xml", {method:"POST",body:JSON.stringify({json:$("convert-input").value})});
    $("convert-output").textContent = result.output; showMessage("convert-message","JSON parsed and converted to XML.");
  } catch(e) { showMessage("convert-message",e.message,true); }
});
$("inspect-xmi").addEventListener("click", async () => {
  const result = await api("/api/xmi");
  $("xmi-result").innerHTML = result.classes.map(c => `<article class="class-card"><h3>◇ ${escapeHtml(c.name)}</h3><ul>${c.attributes.map(a=>`<li>${escapeHtml(a)}</li>`).join("") || "<li>No attributes found</li>"}</ul></article>`).join("");
});
(async function init() {
  await loadProducts();
  $("convert-input").value = $("generated-xml").textContent;
})();
