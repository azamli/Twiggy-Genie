export const token = {
  get: () => localStorage.getItem("token"),
  set: (t) => localStorage.setItem("token", t),
  clear: () => localStorage.removeItem("token"),
};

async function request(path, method = "GET", body) {
  const open = path.startsWith("/restaurants") || path.startsWith("/auth");
  if (!token.get() && !open) {
    window.dispatchEvent(new Event("need-login"));
    throw new Error("Please log in to continue");
  }
  const res = await fetch("/api" + path, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token.get() && { Authorization: `Bearer ${token.get()}` }),
    },
    body: body && JSON.stringify(body),
  });
  if (res.ok) return res;
  if (res.status === 401 && token.get()) {
    token.clear();
    location.reload();
  }
  const data = await res.json().catch(() => ({}));
  throw new Error(typeof data.detail === "string" ? data.detail : "Please check the details and try again");
}

export const api = {
  get: (p) => request(p).then((r) => r.json()),
  post: (p, b) => request(p, "POST", b).then((r) => r.json()),
  put: (p, b) => request(p, "PUT", b).then((r) => r.json()),
};

// Reads Genie's server-sent events
export async function chat(message, onEvent) {
  const res = await request("/chat", "POST", { message });
  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return;
    buffer += value;
    const parts = buffer.split("\n\n");
    buffer = parts.pop();
    parts.forEach((p) => onEvent(JSON.parse(p.replace(/^data: /, ""))));
  }
}
