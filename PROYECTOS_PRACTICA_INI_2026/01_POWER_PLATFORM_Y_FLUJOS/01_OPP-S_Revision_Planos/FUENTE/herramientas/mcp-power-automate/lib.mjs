import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

// Cliente público de Microsoft (Azure CLI), pre-autorizado para la API de Power Automate.
export const CLIENT_ID = "04b07795-8ddb-461a-bbee-02f9e1bf7b46";
export const TENANT = process.env.PA_TENANT_ID || "organizations";
export const SCOPE = "https://service.flow.microsoft.com//.default offline_access openid profile";

const STORE_DIR = path.join(os.homedir(), ".power-automate-mcp");
const STORE_FILE = path.join(STORE_DIR, "token.json");

export function loadToken() {
  try {
    return JSON.parse(fs.readFileSync(STORE_FILE, "utf8"));
  } catch {
    return null;
  }
}

export function saveToken(data) {
  fs.mkdirSync(STORE_DIR, { recursive: true });
  fs.writeFileSync(STORE_FILE, JSON.stringify(data, null, 2), { mode: 0o600 });
}

export function decodeJwt(jwt) {
  try {
    return JSON.parse(Buffer.from(jwt.split(".")[1], "base64url").toString("utf8"));
  } catch {
    return {};
  }
}

export async function tokenRequest(tenant, form) {
  const r = await fetch(`https://login.microsoftonline.com/${tenant}/oauth2/v2.0/token`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ client_id: CLIENT_ID, ...form }),
  });
  const j = await r.json();
  if (!r.ok) {
    const detalle = (j.error_description || "").split(/\r?\n/)[0];
    throw new Error(`Autenticación rechazada (${j.error}): ${detalle}`);
  }
  return j;
}

export function tokenRecord(j, previous = {}) {
  const claims = decodeJwt(j.access_token);
  return {
    tenant_id: claims.tid || previous.tenant_id,
    upn: claims.upn || claims.unique_name || previous.upn,
    access_token: j.access_token,
    refresh_token: j.refresh_token || previous.refresh_token,
    expires_at: Date.now() + (j.expires_in || 3600) * 1000,
  };
}

export async function getAccessToken() {
  const t = loadToken();
  if (!t?.refresh_token) {
    const login = path.join(path.dirname(fileURLToPath(import.meta.url)), "login.mjs");
    throw new Error(`No hay sesión iniciada. Ejecuta: node "${login}"`);
  }
  if (t.access_token && t.expires_at > Date.now() + 120000) return t.access_token;
  const j = await tokenRequest(t.tenant_id || TENANT, {
    grant_type: "refresh_token",
    refresh_token: t.refresh_token,
    scope: SCOPE,
  });
  const nuevo = tokenRecord(j, t);
  saveToken(nuevo);
  return nuevo.access_token;
}
