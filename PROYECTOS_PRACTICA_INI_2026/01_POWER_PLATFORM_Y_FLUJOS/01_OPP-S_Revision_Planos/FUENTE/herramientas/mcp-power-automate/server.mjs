// Servidor MCP (stdio, JSON-RPC) para leer y editar flujos de nube de Power Automate,
// incluidos los que no están en una solución. Sin dependencias externas.
import readline from "node:readline";
import fs from "node:fs";
import path from "node:path";
import { getAccessToken } from "./lib.mjs";

const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const API_VERSION = "api-version=2016-11-01";
const WORKDIR = process.env.PA_MCP_WORKDIR || path.join(process.cwd(), "flujos");
const GUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

// ---------- API de Power Automate ----------

async function api(method, url, body) {
  const token = await getAccessToken();
  const full = url.startsWith("http") ? url : `${API}${url}${url.includes("?") ? "&" : "?"}${API_VERSION}`;
  const r = await fetch(full, {
    method,
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await r.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }
  if (!r.ok) {
    const msg = data?.error?.message || String(text).slice(0, 800);
    throw new Error(`HTTP ${r.status} en ${method} ${url.split("?")[0]}: ${msg}`);
  }
  return data;
}

async function listAll(url) {
  const out = [];
  let next = url;
  while (next) {
    const page = await api("GET", next);
    out.push(...(page?.value || []));
    next = page?.nextLink;
  }
  return out;
}

let envCache = null;
async function environments() {
  envCache ??= await listAll("/environments");
  return envCache;
}

async function resolveEnv(env) {
  const list = await environments();
  if (!env || env.toLowerCase() === "default") {
    const def = list.find((e) => e.properties?.isDefault);
    if (!def) throw new Error("No se encontró el entorno por defecto.");
    return def.name;
  }
  const hit = list.find((e) => e.name === env || e.properties?.displayName?.toLowerCase() === env.toLowerCase());
  if (!hit) throw new Error(`Entorno no encontrado: ${env}. Usa pa_list_environments.`);
  return hit.name;
}

async function listFlows(envName) {
  const byId = new Map();
  for (const f of await listAll(`/environments/${envName}/flows`)) byId.set(f.name, f);
  try {
    for (const f of await listAll(`/environments/${envName}/flows?$filter=search('team')`)) byId.set(f.name, f);
  } catch {
    // Algunos entornos no aceptan el filtro de flujos compartidos; se continúa con los propios.
  }
  return [...byId.values()];
}

async function resolveFlow(envName, flow) {
  if (GUID.test(flow)) return flow;
  const matches = (await listFlows(envName)).filter(
    (f) => f.properties?.displayName?.toLowerCase() === flow.toLowerCase()
  );
  if (matches.length === 0) throw new Error(`Flujo no encontrado: ${flow}. Usa pa_list_flows.`);
  if (matches.length > 1) throw new Error(`Hay ${matches.length} flujos llamados "${flow}". Usa su ID.`);
  return matches[0].name;
}

// ---------- Utilidades ----------

const safeName = (s) => String(s).replace(/[<>:"/\\|?*\x00-\x1f]/g, "_").trim().slice(0, 80);
const stamp = () => new Date().toISOString().replace(/[:.]/g, "-");

function writeJson(dir, file, data) {
  fs.mkdirSync(dir, { recursive: true });
  const full = path.join(dir, file);
  fs.writeFileSync(full, JSON.stringify(data, null, 2), "utf8");
  return full;
}

function outline(actions, depth = 0, lines = []) {
  for (const [name, a] of Object.entries(actions || {})) {
    lines.push(`${"  ".repeat(depth)}- ${name} (${a.type}${a.inputs?.host?.operationId ? ": " + a.inputs.host.operationId : ""})`);
    outline(a.actions, depth + 1, lines);
    if (a.else) {
      lines.push(`${"  ".repeat(depth + 1)}[else]`);
      outline(a.else.actions, depth + 2, lines);
    }
    for (const [caseName, c] of Object.entries(a.cases || {})) {
      lines.push(`${"  ".repeat(depth + 1)}[caso ${caseName}]`);
      outline(c.actions, depth + 2, lines);
    }
    if (a.default) {
      lines.push(`${"  ".repeat(depth + 1)}[predeterminado]`);
      outline(a.default.actions, depth + 2, lines);
    }
  }
  return lines;
}

function snapshot(envName, flowId, flow) {
  const p = flow.properties || {};
  return {
    flowId,
    environment: envName,
    displayName: p.displayName,
    state: p.state,
    lastModifiedTime: p.lastModifiedTime,
    definition: p.definition,
    connectionReferences: p.connectionReferences,
  };
}

// ---------- Herramientas ----------

const envProp = {
  type: "string",
  description: "Nombre (GUID con prefijo, p. ej. Default-xxxx) o nombre visible del entorno. 'default' o vacío = entorno por defecto.",
};
const flowProp = { type: "string", description: "ID (GUID) o nombre visible exacto del flujo." };

const tools = [
  {
    name: "pa_list_environments",
    description: "Lista los entornos de Power Automate a los que tiene acceso la cuenta.",
    inputSchema: { type: "object", properties: {} },
    annotations: { readOnlyHint: true },
    handler: async () =>
      (await environments()).map((e) => ({
        name: e.name,
        displayName: e.properties?.displayName,
        isDefault: !!e.properties?.isDefault,
      })),
  },
  {
    name: "pa_list_flows",
    description: "Lista los flujos de nube propios y compartidos de un entorno, estén o no en una solución.",
    inputSchema: {
      type: "object",
      properties: { environment: envProp, search: { type: "string", description: "Texto a buscar en el nombre visible." } },
    },
    annotations: { readOnlyHint: true },
    handler: async ({ environment, search }) => {
      const envName = await resolveEnv(environment);
      const flows = (await listFlows(envName))
        .map((f) => ({
          id: f.name,
          displayName: f.properties?.displayName,
          state: f.properties?.state,
          lastModified: f.properties?.lastModifiedTime,
        }))
        .filter((f) => !search || f.displayName?.toLowerCase().includes(search.toLowerCase()))
        .sort((a, b) => (a.displayName || "").localeCompare(b.displayName || ""));
      return { environment: envName, total: flows.length, flows };
    },
  },
  {
    name: "pa_get_flow",
    description:
      "Descarga la definición completa de un flujo a un archivo JSON local (para editarlo) y devuelve el esquema de disparadores y acciones.",
    inputSchema: {
      type: "object",
      properties: {
        environment: envProp,
        flow: flowProp,
        output_dir: { type: "string", description: `Carpeta de salida. Por defecto: ${WORKDIR}` },
      },
      required: ["flow"],
    },
    annotations: { readOnlyHint: true },
    handler: async ({ environment, flow, output_dir }) => {
      const envName = await resolveEnv(environment);
      const flowId = await resolveFlow(envName, flow);
      const data = snapshot(envName, flowId, await api("GET", `/environments/${envName}/flows/${flowId}`));
      if (!data.definition) throw new Error("La respuesta no incluyó la definición del flujo.");
      const file = writeJson(output_dir || WORKDIR, `${safeName(data.displayName)}__${flowId}.json`, data);
      return [
        `Flujo: ${data.displayName} (${data.state})`,
        `Archivo: ${file}`,
        "",
        "Disparadores:",
        ...outline(data.definition.triggers),
        "",
        "Acciones:",
        ...outline(data.definition.actions),
      ].join("\n");
    },
  },
  {
    name: "pa_update_flow",
    description:
      "Publica en Power Automate la definición de un archivo JSON generado por pa_get_flow (y editado). Antes guarda un respaldo de la versión actual.",
    inputSchema: {
      type: "object",
      properties: {
        environment: envProp,
        flow: flowProp,
        file_path: { type: "string", description: "Ruta del JSON con 'definition' (y opcionalmente 'connectionReferences' y 'displayName')." },
      },
      required: ["flow", "file_path"],
    },
    annotations: { destructiveHint: true },
    handler: async ({ environment, flow, file_path }) => {
      const envName = await resolveEnv(environment);
      const flowId = await resolveFlow(envName, flow);
      const local = JSON.parse(fs.readFileSync(file_path, "utf8"));
      if (!local.definition) throw new Error("El archivo no contiene 'definition'.");
      if (local.flowId && local.flowId !== flowId) {
        throw new Error(`El archivo es del flujo ${local.flowId}, no de ${flowId}.`);
      }
      const current = await api("GET", `/environments/${envName}/flows/${flowId}`);
      const backup = writeJson(
        path.join(path.dirname(file_path), "respaldos"),
        `${safeName(current.properties?.displayName)}__${flowId}__${stamp()}.json`,
        snapshot(envName, flowId, current)
      );
      await api("PATCH", `/environments/${envName}/flows/${flowId}`, {
        properties: {
          displayName: local.displayName || current.properties?.displayName,
          definition: local.definition,
          connectionReferences: local.connectionReferences || current.properties?.connectionReferences,
        },
      });
      return `Flujo actualizado: ${local.displayName || current.properties?.displayName}\nRespaldo previo: ${backup}`;
    },
  },
  {
    name: "pa_set_flow_state",
    description: "Activa (on) o desactiva (off) un flujo.",
    inputSchema: {
      type: "object",
      properties: { environment: envProp, flow: flowProp, state: { type: "string", enum: ["on", "off"] } },
      required: ["flow", "state"],
    },
    annotations: { destructiveHint: true },
    handler: async ({ environment, flow, state }) => {
      const envName = await resolveEnv(environment);
      const flowId = await resolveFlow(envName, flow);
      await api("POST", `/environments/${envName}/flows/${flowId}/${state === "on" ? "start" : "stop"}`);
      return `Flujo ${state === "on" ? "activado" : "desactivado"}: ${flowId}`;
    },
  },
  {
    name: "pa_list_runs",
    description: "Lista las ejecuciones recientes de un flujo con su estado y error.",
    inputSchema: {
      type: "object",
      properties: { environment: envProp, flow: flowProp, top: { type: "number", description: "Cantidad (por defecto 10)." } },
      required: ["flow"],
    },
    annotations: { readOnlyHint: true },
    handler: async ({ environment, flow, top = 10 }) => {
      const envName = await resolveEnv(environment);
      const flowId = await resolveFlow(envName, flow);
      const page = await api("GET", `/environments/${envName}/flows/${flowId}/runs?$top=${Math.min(Math.max(top, 1), 50)}`);
      return (page?.value || []).map((r) => ({
        runId: r.name,
        status: r.properties?.status,
        start: r.properties?.startTime,
        end: r.properties?.endTime,
        error: r.properties?.error?.message?.slice(0, 300),
      }));
    },
  },
  {
    name: "pa_get_run",
    description: "Muestra el resultado de cada acción de una ejecución (útil para diagnosticar fallos).",
    inputSchema: {
      type: "object",
      properties: { environment: envProp, flow: flowProp, run_id: { type: "string" } },
      required: ["flow", "run_id"],
    },
    annotations: { readOnlyHint: true },
    handler: async ({ environment, flow, run_id }) => {
      const envName = await resolveEnv(environment);
      const flowId = await resolveFlow(envName, flow);
      const actions = await listAll(`/environments/${envName}/flows/${flowId}/runs/${run_id}/actions`);
      return actions.map((a) => ({
        action: a.name,
        status: a.properties?.status,
        code: a.properties?.code,
        error: a.properties?.error?.message?.slice(0, 300),
      }));
    },
  },
];

// ---------- Protocolo MCP (JSON-RPC por stdio) ----------

const send = (msg) => process.stdout.write(JSON.stringify(msg) + "\n");

async function handle(method, params) {
  switch (method) {
    case "initialize":
      return {
        protocolVersion: params?.protocolVersion || "2025-06-18",
        capabilities: { tools: {} },
        serverInfo: { name: "power-automate", version: "1.0.0" },
        instructions:
          "Para editar un flujo: pa_get_flow (descarga JSON), editar el archivo, pa_update_flow (publica con respaldo previo). Confirmar con el usuario antes de pa_update_flow o pa_set_flow_state.",
      };
    case "ping":
      return {};
    case "tools/list":
      return { tools: tools.map(({ handler, ...t }) => t) };
    case "tools/call": {
      const tool = tools.find((t) => t.name === params?.name);
      if (!tool) throw Object.assign(new Error(`Herramienta desconocida: ${params?.name}`), { code: -32602 });
      try {
        const out = await tool.handler(params.arguments || {});
        return { content: [{ type: "text", text: typeof out === "string" ? out : JSON.stringify(out, null, 2) }] };
      } catch (e) {
        return { content: [{ type: "text", text: `Error: ${e.message}` }], isError: true };
      }
    }
    default:
      throw Object.assign(new Error(`Método no soportado: ${method}`), { code: -32601 });
  }
}

readline.createInterface({ input: process.stdin }).on("line", async (line) => {
  if (!line.trim()) return;
  let msg;
  try {
    msg = JSON.parse(line);
  } catch {
    return;
  }
  if (msg.id === undefined || msg.id === null) return; // notificaciones
  try {
    send({ jsonrpc: "2.0", id: msg.id, result: await handle(msg.method, msg.params) });
  } catch (e) {
    send({ jsonrpc: "2.0", id: msg.id, error: { code: e.code || -32603, message: e.message } });
  }
});
