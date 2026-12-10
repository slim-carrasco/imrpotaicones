/* Cliente HTTP de la API */
const API = (() => {
  async function req(path, opts = {}) {
    const init = { credentials: "same-origin", ...opts };
    if (init.body && !(init.body instanceof FormData)) {
      init.headers = { "Content-Type": "application/json", ...(init.headers || {}) };
      init.body = JSON.stringify(init.body);
    }
    const res = await fetch(path, init);
    const base = path.split("?")[0];
    if (res.status === 401 && base !== "/api/login" && base !== "/api/sesion") {
      document.dispatchEvent(new CustomEvent("sesion-expirada"));
    }
    const tipo = res.headers.get("content-type") || "";
    const data = tipo.includes("application/json") ? await res.json() : await res.text();
    if (!res.ok) {
      const msg = (data && data.detail) ? (typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail)) : "Error del servidor";
      throw new Error(msg);
    }
    return data;
  }
  return {
    get: (p) => req(p),
    post: (p, body) => req(p, { method: "POST", body: body || {} }),
    put: (p, body) => req(p, { method: "PUT", body: body || {} }),
    del: (p) => req(p, { method: "DELETE" }),
    upload: (p, form) => req(p, { method: "POST", body: form }),
    url: (p) => p,
  };
})();
