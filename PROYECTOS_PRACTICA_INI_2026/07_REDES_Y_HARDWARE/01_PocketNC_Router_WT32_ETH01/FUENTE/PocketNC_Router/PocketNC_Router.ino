/*
  PocketNC_Router — WT32-ETH01 como router WiFi <-> Ethernet para la Pocket NC (Penta Machine)

     [Chromebook / celular] ~~WiFi "PocketNC"~~ [WT32-ETH01] ==cable== [BeagleBone / Pocket NC]
          red 192.168.4.x                                          red 192.168.5.x

  - El WT32 crea la red WiFi y da IP a los equipos que se conectan (192.168.4.x).
  - Por Ethernet le da IP a la BeagleBone con su propio servidor DHCP (192.168.5.2 en adelante).
  - Reenvía el tráfico entre las dos redes (NAPT), así que la BeagleBone no necesita
    ninguna configuración especial.
  - Página de estado en http://192.168.4.1  -> muestra la IP de la Pocket NC y un botón para abrirla.

  Requiere el core ESP32 de Arduino 3.x (probado con 3.3.12). El 2.0.x NO sirve (no tiene IP_FORWARD).
  Placa en Arduino: "ESP32 Dev Module".
*/

#include <WiFi.h>
#include <ETH.h>
#include <WebServer.h>

#include "esp_netif.h"
#include "esp_netif_net_stack.h"
#include "dhcpserver/dhcpserver.h"
#include "dhcpserver/dhcpserver_options.h"
#include "lwip/ip4_addr.h"
#include "lwip/etharp.h"

// ---------------- Configuración (puedes cambiar esto) ----------------
const char *AP_SSID = "PocketNC";
const char *AP_PASS = "CAMBIAR_CLAVE";   // mínimo 8 caracteres. Clave real retirada de esta copia (ver README)
const int AP_CHANNEL = 6;
const int AP_MAX_CLIENTS = 4;

IPAddress AP_IP(192, 168, 4, 1);
IPAddress AP_MASK(255, 255, 255, 0);
IPAddress AP_LEASE_START(192, 168, 4, 2);

IPAddress LAN_IP(192, 168, 5, 1);
IPAddress LAN_MASK(255, 255, 255, 0);
// Rango de IPs que se entregan por Ethernet (la Pocket NC recibirá la primera: .2)
const uint8_t LAN_POOL_FIRST = 2;
const uint8_t LAN_POOL_LAST = 20;

// ---------------- Pines del WT32-ETH01 (no tocar) ----------------
#define WT32_PHY_TYPE  ETH_PHY_LAN8720
#define WT32_PHY_ADDR  1
#define WT32_PHY_MDC   23
#define WT32_PHY_MDIO  18
#define WT32_PHY_POWER 16   // habilita el oscilador de 50 MHz del LAN8720
#define WT32_CLK_MODE  ETH_CLOCK_GPIO0_IN

// ---------------- Estado ----------------
WebServer server(80);
static dhcps_t *lanDhcps = nullptr;
static bool lanDhcpsRunning = false;

static volatile uint32_t lastLeaseIp = 0;     // en orden de red (como lwIP)
static uint8_t lastLeaseMac[6] = {0};
static volatile bool newLeasePending = false;

struct ArpEntry {
  uint32_t ip;
  uint8_t mac[6];
};
static ArpEntry arpList[ARP_TABLE_SIZE];
static int arpCount = 0;

// ---------------- Utilidades ----------------
static String ipToStr(uint32_t ipNetOrder) {
  return IPAddress(ipNetOrder).toString();
}

static String macToStr(const uint8_t *m) {
  char b[18];
  snprintf(b, sizeof(b), "%02X:%02X:%02X:%02X:%02X:%02X", m[0], m[1], m[2], m[3], m[4], m[5]);
  return String(b);
}

// La IP que mejor representa a la Pocket NC: el último préstamo DHCP o, si no hay, lo que se vea en ARP.
static uint32_t pocketIp() {
  if (lastLeaseIp) return lastLeaseIp;
  if (arpCount > 0) return arpList[0].ip;
  return 0;
}

// ---------------- Servidor DHCP en el puerto Ethernet ----------------
// Se llama desde el hilo de lwIP: solo guardar datos, nada de Serial aquí.
static void onLanLease(void *, u8_t ip[4], u8_t mac[6]) {
  lastLeaseIp = (uint32_t)ip[0] | ((uint32_t)ip[1] << 8) | ((uint32_t)ip[2] << 16) | ((uint32_t)ip[3] << 24);
  memcpy(lastLeaseMac, mac, 6);
  newLeasePending = true;
}

static esp_err_t startLanDhcpsInTcpip(void *) {
  struct netif *nif = (struct netif *)esp_netif_get_netif_impl(ETH.netif());
  if (!nif) return ESP_FAIL;

  lanDhcps = dhcps_new();
  if (!lanDhcps) return ESP_ERR_NO_MEM;

  ip4_addr_t mask;
  IP4_ADDR(&mask, LAN_MASK[0], LAN_MASK[1], LAN_MASK[2], LAN_MASK[3]);
  dhcps_set_option_info(lanDhcps, SUBNET_MASK, &mask, sizeof(mask));

  dhcps_lease_t lease;
  lease.enable = true;
  IP4_ADDR(&lease.start_ip, LAN_IP[0], LAN_IP[1], LAN_IP[2], LAN_POOL_FIRST);
  IP4_ADDR(&lease.end_ip, LAN_IP[0], LAN_IP[1], LAN_IP[2], LAN_POOL_LAST);
  dhcps_set_option_info(lanDhcps, REQUESTED_IP_ADDRESS, &lease, sizeof(lease));

  // Ofrecer el WT32 como puerta de enlace (no DNS: esta red no tiene internet)
  dhcps_offer_t offer = OFFER_ROUTER;
  dhcps_set_option_info(lanDhcps, ROUTER_SOLICITATION_ADDRESS, &offer, sizeof(offer));

  dhcps_set_new_lease_cb(lanDhcps, onLanLease, nullptr);

  ip4_addr_t serverIp;
  IP4_ADDR(&serverIp, LAN_IP[0], LAN_IP[1], LAN_IP[2], LAN_IP[3]);
  return dhcps_start(lanDhcps, nif, serverIp) == ERR_OK ? ESP_OK : ESP_FAIL;
}

// Copia las entradas ARP que pertenecen al puerto Ethernet (equipos vistos en el cable).
static esp_err_t readEthArpInTcpip(void *) {
  struct netif *ethNif = (struct netif *)esp_netif_get_netif_impl(ETH.netif());
  int n = 0;
  for (size_t i = 0; i < ARP_TABLE_SIZE; i++) {
    ip4_addr_t *ip;
    struct netif *nif;
    struct eth_addr *eth;
    if (etharp_get_entry(i, &ip, &nif, &eth) && nif == ethNif) {
      arpList[n].ip = ip4_addr_get_u32(ip);
      memcpy(arpList[n].mac, eth->addr, 6);
      n++;
    }
  }
  arpCount = n;
  return ESP_OK;
}

// ---------------- Eventos de red ----------------
void onNetEvent(arduino_event_id_t event, arduino_event_info_t info) {
  switch (event) {
    case ARDUINO_EVENT_ETH_START:        Serial.println("[ETH] iniciado"); break;
    case ARDUINO_EVENT_ETH_CONNECTED:    Serial.println("[ETH] cable conectado"); break;
    case ARDUINO_EVENT_ETH_DISCONNECTED: Serial.println("[ETH] cable DESCONECTADO"); break;
    case ARDUINO_EVENT_WIFI_AP_START:    Serial.println("[WiFi] red creada"); break;
    case ARDUINO_EVENT_WIFI_AP_STACONNECTED:
      Serial.println("[WiFi] un equipo se conectó");
      break;
    case ARDUINO_EVENT_WIFI_AP_STADISCONNECTED:
      Serial.println("[WiFi] un equipo se desconectó");
      break;
    case ARDUINO_EVENT_WIFI_AP_STAIPASSIGNED:
      Serial.printf("[WiFi] IP entregada por WiFi: %s\n", IPAddress(info.wifi_ap_staipassigned.ip.addr).toString().c_str());
      break;
    default: break;
  }
}

// ---------------- Página web ----------------
void handleRoot() {
  esp_netif_tcpip_exec(readEthArpInTcpip, nullptr);
  uint32_t pip = pocketIp();

  String h;
  h.reserve(3000);
  h += F("<!doctype html><html lang=es><head><meta charset=utf-8>"
         "<meta name=viewport content='width=device-width,initial-scale=1'>"
         "<meta http-equiv=refresh content=10><title>Router Pocket NC</title>"
         "<style>body{font-family:system-ui,sans-serif;max-width:640px;margin:24px auto;padding:0 16px;"
         "background:#f5f6f8;color:#1d2330}h1{font-size:1.4em}.card{background:#fff;border-radius:10px;"
         "padding:16px;margin:12px 0;box-shadow:0 1px 3px #0002}.ok{color:#0a7d32}.bad{color:#b3261e}"
         ".btn{display:block;text-align:center;background:#1d5fd1;color:#fff;padding:16px;border-radius:10px;"
         "font-size:1.2em;text-decoration:none;margin:12px 0}td{padding:4px 12px 4px 0}"
         "code{background:#eef;padding:1px 4px;border-radius:4px}</style></head><body>"
         "<h1>Router Pocket NC</h1>");

  if (pip) {
    String url = "http://" + ipToStr(pip) + "/";
    h += "<a class=btn href='" + url + "'>Abrir Pocket NC (" + ipToStr(pip) + ")</a>";
  } else {
    h += F("<div class=card><b class=bad>Todavía no se detecta la Pocket NC por el cable.</b><br>"
           "Revisa que el cable Ethernet esté conectado a la máquina y que la máquina esté encendida. "
           "La página se actualiza sola cada 10 s.</div>");
  }

  h += F("<div class=card><table>");
  h += "<tr><td>Cable Ethernet</td><td>";
  h += ETH.linkUp() ? "<b class=ok>conectado</b> (" + String(ETH.linkSpeed()) + " Mbps" + (ETH.fullDuplex() ? ", full" : ", half") + ")"
                    : String("<b class=bad>desconectado</b>");
  h += "</td></tr>";
  h += "<tr><td>Servidor DHCP (cable)</td><td>" + String(lanDhcpsRunning ? "<b class=ok>activo</b>" : "<b class=bad>falló</b>") + "</td></tr>";
  h += "<tr><td>IP del WT32 (WiFi)</td><td><code>" + AP_IP.toString() + "</code></td></tr>";
  h += "<tr><td>IP del WT32 (cable)</td><td><code>" + LAN_IP.toString() + "</code></td></tr>";
  h += "<tr><td>Equipos en WiFi</td><td>" + String(WiFi.AP.stationCount()) + "</td></tr>";
  if (lastLeaseIp) {
    h += "<tr><td>Último préstamo DHCP</td><td><code>" + ipToStr(lastLeaseIp) + "</code> → " + macToStr(lastLeaseMac) + "</td></tr>";
  }
  h += F("</table></div>");

  h += F("<div class=card><b>Equipos vistos en el cable (ARP)</b><table>");
  if (arpCount == 0) h += F("<tr><td>ninguno todavía</td></tr>");
  for (int i = 0; i < arpCount; i++) {
    h += "<tr><td><code>" + ipToStr(arpList[i].ip) + "</code></td><td>" + macToStr(arpList[i].mac) + "</td></tr>";
  }
  h += F("</table></div>");

  h += "<p style='color:#666;font-size:.9em'>Encendido hace " + String(millis() / 60000) + " min</p>";
  h += F("</body></html>");
  server.send(200, "text/html; charset=utf-8", h);
}

// Atajo: http://192.168.4.1/pnc te lleva directo a la máquina
void handleGoPocket() {
  uint32_t pip = pocketIp();
  if (!pip) {
    server.sendHeader("Location", "/");
    server.send(302, "text/plain", "");
    return;
  }
  server.sendHeader("Location", "http://" + ipToStr(pip) + "/");
  server.send(302, "text/plain", "");
}

// ---------------- setup / loop ----------------
void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println();
  Serial.println("=== PocketNC_Router (WT32-ETH01) ===");

  Network.onEvent(onNetEvent);

  // 1) Red WiFi propia
  WiFi.AP.begin();
  WiFi.AP.config(AP_IP, AP_IP, AP_MASK, AP_LEASE_START);
  if (!WiFi.AP.create(AP_SSID, AP_PASS, AP_CHANNEL, 0, AP_MAX_CLIENTS)) {
    Serial.println("ERROR: no se pudo crear la red WiFi");
  }
  if (!WiFi.AP.waitStatusBits(ESP_NETIF_STARTED_BIT, 3000)) {
    Serial.println("ERROR: la red WiFi no arrancó");
  }

  // 2) Ethernet del WT32-ETH01 con IP fija
  if (!ETH.begin(WT32_PHY_TYPE, WT32_PHY_ADDR, WT32_PHY_MDC, WT32_PHY_MDIO, WT32_PHY_POWER, WT32_CLK_MODE)) {
    Serial.println("ERROR: no arrancó el Ethernet (¿la placa es WT32-ETH01?)");
  }
  ETH.config(LAN_IP, IPAddress(0, 0, 0, 0), LAN_MASK);

  // 3) Servidor DHCP en el cable, para que la BeagleBone reciba IP sola
  lanDhcpsRunning = (esp_netif_tcpip_exec(startLanDhcpsInTcpip, nullptr) == ESP_OK);
  Serial.printf("[ETH] servidor DHCP: %s\n", lanDhcpsRunning ? "activo" : "FALLÓ");

  // 4) Reenvío WiFi -> cable con NAPT (la BeagleBone ve las peticiones como si vinieran del WT32)
  if (!WiFi.AP.enableNAPT(true)) {
    Serial.println("ERROR: no se pudo activar NAPT");
  }

  // 5) Página de estado
  server.on("/", handleRoot);
  server.on("/pnc", handleGoPocket);
  server.onNotFound(handleRoot);
  server.begin();

  Serial.printf("Listo. Conéctate a la WiFi \"%s\" (clave: %s) y abre http://%s\n", AP_SSID, AP_PASS, AP_IP.toString().c_str());
}

void loop() {
  server.handleClient();

  if (newLeasePending) {
    newLeasePending = false;
    Serial.printf("[ETH] La Pocket NC recibió la IP %s (MAC %s)\n", ipToStr(lastLeaseIp).c_str(), macToStr(lastLeaseMac).c_str());
    Serial.printf("      Ábrela desde la WiFi en: http://%s/\n", ipToStr(lastLeaseIp).c_str());
  }

  static uint32_t lastReport = 0;
  if (millis() - lastReport > 30000) {
    lastReport = millis();
    esp_netif_tcpip_exec(readEthArpInTcpip, nullptr);
    Serial.printf("[estado] cable:%s  wifi:%d equipo(s)  pocketnc:%s\n", ETH.linkUp() ? "OK" : "--", WiFi.AP.stationCount(),
                  pocketIp() ? ipToStr(pocketIp()).c_str() : "sin detectar");
  }
  delay(2);
}
