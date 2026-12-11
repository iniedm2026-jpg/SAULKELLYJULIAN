// Inicia sesión en Microsoft (código de autorización + PKCE) y guarda el token de actualización.
// Uso: node login.mjs [correo@pancanal.com]
import http from "node:http";
import crypto from "node:crypto";
import { execFile } from "node:child_process";
import { CLIENT_ID, SCOPE, TENANT, tokenRequest, tokenRecord, saveToken } from "./lib.mjs";

const loginHint = process.argv[2];
const verifier = crypto.randomBytes(32).toString("base64url");
const challenge = crypto.createHash("sha256").update(verifier).digest("base64url");
const state = crypto.randomBytes(16).toString("hex");

const server = http.createServer();
await new Promise((resolve) => server.listen(0, resolve));
const redirectUri = `http://localhost:${server.address().port}`;

const authUrl = new URL(`https://login.microsoftonline.com/${TENANT}/oauth2/v2.0/authorize`);
authUrl.search = new URLSearchParams({
  client_id: CLIENT_ID,
  response_type: "code",
  redirect_uri: redirectUri,
  scope: SCOPE,
  code_challenge: challenge,
  code_challenge_method: "S256",
  state,
  prompt: "select_account",
  ...(loginHint ? { login_hint: loginHint } : {}),
}).toString();

const escapeHtml = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

try {
  const code = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("Tiempo de espera agotado (5 minutos).")), 300000);
    server.on("request", (req, res) => {
      const u = new URL(req.url, redirectUri);
      if (u.pathname !== "/") {
        res.writeHead(404).end();
        return;
      }
      const code = u.searchParams.get("state") === state ? u.searchParams.get("code") : null;
      const error = u.searchParams.get("error_description") || "Respuesta inválida.";
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.end(code
        ? "<h3>Sesión iniciada. Puedes cerrar esta pestaña y volver a Claude Code.</h3>"
        : `<h3>No se pudo iniciar sesión: ${escapeHtml(error)}</h3>`);
      clearTimeout(timer);
      code ? resolve(code) : reject(new Error(error));
    });
    console.log("Abriendo el navegador para iniciar sesión...");
    console.log("Si no se abre, copia esta URL en el navegador:\n" + authUrl.toString());
    execFile("rundll32", ["url.dll,FileProtocolHandler", authUrl.toString()]);
  });

  const j = await tokenRequest(TENANT, {
    grant_type: "authorization_code",
    code,
    redirect_uri: redirectUri,
    code_verifier: verifier,
    scope: SCOPE,
  });
  const record = tokenRecord(j);
  saveToken(record);
  console.log(`Sesión guardada para ${record.upn}.`);
} catch (e) {
  console.error("Error: " + e.message);
  process.exitCode = 1;
} finally {
  server.close();
}
