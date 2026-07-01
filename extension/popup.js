const serverInput = document.getElementById("server");
const btn = document.getElementById("save");
const msg = document.getElementById("msg");

chrome.storage.local.get(["retainServer"], ({ retainServer }) => {
  serverInput.value = retainServer || "http://localhost:8000";
});

serverInput.addEventListener("change", () => {
  chrome.storage.local.set({ retainServer: serverInput.value.trim().replace(/\/$/, "") });
});

btn.addEventListener("click", async () => {
  msg.className = "msg";
  msg.textContent = "Saving…";
  btn.disabled = true;

  const server = (serverInput.value || "http://localhost:8000").trim().replace(/\/$/, "");
  chrome.storage.local.set({ retainServer: server });

  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab || !tab.url) throw new Error("No active tab URL.");

    const res = await fetch(`${server}/articles`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: tab.url, generate_cards: true }),
    });

    if (!res.ok) {
      let detail = `${res.status}`;
      try { const b = await res.json(); detail = b.detail || detail; } catch {}
      throw new Error(detail);
    }

    const article = await res.json();
    msg.className = "msg ok";
    msg.textContent = `Saved: ${article.title || article.url}`;
  } catch (e) {
    msg.className = "msg err";
    msg.textContent = e.message || "Failed to save.";
  } finally {
    btn.disabled = false;
  }
});