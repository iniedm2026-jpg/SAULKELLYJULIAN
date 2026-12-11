import json, os, sys
R = sys.argv[1]  # research dir
titles = {}
for line in open(os.path.join(R, "index", "_titles.tsv"), encoding="utf-8"):
    i, t = line.rstrip("\n").split("\t", 1)
    titles[i] = t.replace("\\'", "'")

A = []
def a(i, topic, summary, applies):
    A.append({"id": i, "title": titles.get(i, "?"),
              "url": f"https://support.ultimaker.com/s/article/{i}",
              "topic": topic, "summary_en": summary, "applies_s5": applies})

# --- Unboxing, installation, welcome setup
T = "unboxing_installation_welcome"
a("1667411153861", T, "Step-by-step S5 unboxing (locking clips, foam, door seals) and full 'what's in the box' list.", "yes - S5-specific article")
a("1667411045653", T, "S5 installation: location/surface/clearances, Bowden tubes, NFC spool holder, glass plate + clamps, power cable, optional Air Manager/Material Station.", "yes - S5-specific article")
a("1667411295942", T, "Welcome setup wizard: language, data sharing, second print core, materials, network, etc.", "yes - 'applies to ... S3, S5, S6, S7, and S8'")
a("1667417632463", T, "Installing the second print core during the welcome setup; print cores carry an EEPROM chip.", "yes - 'S3, S5, and S7'")
a("1667417952533", T, "Loading materials for the first time as part of the welcome setup.", "yes - 'applies to UltiMaker S series printers'")
a("1667411043980", T, "Preparing and starting a print (Cura, network, USB) on S series printers.", "yes - 'S3, S5, S6, S7, and S8'")
a("000002873", T, "Overview of the S series printing process (preparation, leveling, printing, flow sensor).", "yes - 'S3, S5, S6, S7, and S8'")
a("1667410778241", T, "Download page for S5 user manuals (EN v2.4 2020; other languages 2018) and S5/Pro Bundle quick start guide.", "yes - S5-specific")
a("1667412438821", T, "Where to find user manuals for UltiMaker products.", "yes - general (links S5)")
a("s-series-repacking-instructions", T, "How to repack S series printers/peripherals in original packaging for transport or warranty.", "yes - S series")
a("1667418044544", T, "Compatible software for S series (Cura, Digital Factory, Essentials, account registration).", "yes - S series")
a("1667412715982", T, "Where to find the printer serial number (label at the back of S series).", "yes - lists S series models")

# --- Touchscreen / menus / diagnostics
T = "touchscreen_menus_diagnostics"
a("1667337928784", T, "Full description of the S series touchscreen: Status, Configuration and Preferences (Settings / Maintenance / Network); Maintenance > Print head, Build plate, Diagnostics (save logs, limit switch test, active leveling sensor test).", "yes - 'S3, S5, and S7'")
a("1667412437623", T, "PIN code lock for the Options (gear) menu, set from Digital Factory; locks network, sensors, maintenance/diagnostics, firmware.", "yes - 'S series printers and Factor 4'")
a("1838870783225", T, "Setting date/time manually on S3/S5 via login when NTP port 123 is blocked.", "yes - names S3 and S5")
a("1667412438827", T, "Using the printer firewall (Network menu).", "yes - 'S3, S5, S6, S7, S8, and Factor 4'")

# --- Air Manager
T = "air_manager_installation"
a("1667412717074", T, "Step-by-step Air Manager installation on S5/S6 (mounting bracket, Bowden tubes, cover, cable); firmware minimum for newer Air Managers.", "yes - 'for your UltiMaker S5 or S6'")
a("1667337952925", T, "Download page for the Air Manager user/installation manual (EN PDF) and quick start guide.", "yes - Air Manager for S5/S6")
a("1667412700775", T, "Troubleshooting when the S5 does not detect the Air Manager after installation.", "yes - S5-specific")
a("1667412724971", T, "Uninstalling the add-on Air Manager.", "yes - add-on (S5/S6)")
a("1667337922190", T, "Air Manager product information (add-on for S5/S6, integrated on S7/S8).", "yes")
a("1667410778246", T, "Air Manager general operation (filtering up to 95% UFPs, fan, filter status).", "yes")
a("000002859", T, "Air Manager filter not detected (filter detection sensor, usage hours).", "yes - S Series Air Manager")

# --- Material Station / Pro Bundle
T = "material_station_installation"
a("1667412725824", T, "Step-by-step Material Station installation: remove spool holder, accessories list, UMB cable, power extension, Bowden couplings.", "yes - 'compatible with the UltiMaker S5, S6, S7, and S8'")
a("1667337952924", T, "Download page for the Material Station user/installation manual (EN PDF) and QSG.", "yes")
a("1667411549234", T, "Pro Bundle installation order: printer, Material Station, Air Manager (S5/S6), cable connections.", "yes - lists S5")
a("1667337567857", T, "S5 Pro Bundle installation and user manual download page.", "yes - S5 Pro Bundle")
a("1667417396936", T, "Uninstalling the Material Station (two methods).", "yes - S series MS")
a("1667411156037", T, "Main components of the Material Station.", "yes - S series MS")
a("1667410778864", T, "Material Station printing with UltiMaker (NFC-tagged) materials; flow sensor tracks usage written to NFC chip.", "yes - S series MS")

# --- Bowden
T = "bowden_replacement"
a("1667417403331", T, "Replacing the Bowden tubes: part 80-227177 Bowden pack L850 for S5/S6/S7/S8, no tools, 3-5 min.", "yes - names S5")
a("1667412704648", T, "Bowden tube slipping out of the feeder: causes and fixes (not detected by printer).", "yes - S series feeders")
a("tpu-bowden", T, "PTFE Bowden tube service kit for TPU 95A; 850 mm length compatible with S5/S6/S7/S8.", "yes - names S5")

# --- Feeder
T = "feeder_tension_replacement"
a("000002935", T, "Feeder tension: S series feeder components (adjustment bolt, tension indicator, flow sensor, cam clip) and how to adjust.", "yes - includes S series (S3, S5, S7)")
a("1667410780578", T, "Fine knurl feeder kit for S5 Pro Bundle (PVA breaking): full S5 feeder removal/installation (2 bolts per feeder, flow sensor cable); fitted by default from serial BPP-030368.", "yes - S5 (Pro Bundle)")
a("1667433270863", T, "Whether print profiles need updating for the fine knurl feeder kits on S5.", "yes - S5")
a("1667337580379", T, "General feeder troubleshooting (grinding, tension, cleaning).", "partial - generic UltiMaker printers")

# --- Fans / print head
T = "fans_print_head"
a("1667417985391", T, "Replacing the print head front axial fan (part 80-227102), Hex 2 mm, ~20 min; includes disconnecting capacitive sensor wire.", "yes - 'UltiMaker 3, 3 Extended, S3, and S5'")
a("1667338538024", T, "Cleaning the system fans at the back of S3/S5/S7 (electronics/PSU cooling).", "yes - names S5")
a("1667412700999", T, "Flooded print head: causes, prevention (adhesion, nozzle cover, maintenance) and recovery.", "yes - 'applies mainly to the UltiMaker 3, S3, and S5'")

# --- Build plate
T = "build_plate_glass_clamps"
a("glass-build-plate", T, "Glass build plate safety and handling: installation with metal clamps, adhesion, removal, cleaning, damage risks.", "yes - names S5")
a("1667411295939", T, "Removing prints from the glass build plate.", "yes - S5 listed among glass-plate printers")
a("build-plate-drop", T, "Build plate (Z stage) dropping suddenly; lead screw cleaning/lubrication every 3 months or 300-500 h.", "partial - 'all S series'; mostly seen on heavier Z stages")

# --- Firmware
T = "firmware"
a("1667410781982", T, "S series firmware release notes (S3/S5/S7), current Latest 9.0.5 and Stable 9.0.3, archive back to 2018; S5R1 separate build.", "yes - S5 listed")
a("1877434666572", T, "Stable vs Latest firmware channels for S series and Factor 4.", "yes")
a("000002841", T, "Where to download printer firmware (network vs USB).", "yes")
a("1667337565292", T, "Firmware install fails signature verification on old firmware.", "yes - mentions S5")
a("1667410987665", T, "Electronics provisioning after SOM mainboard replacement (S5R2 S5-R2/R3/R4 BOM files); not for S5R1.", "yes - S5R2 only")

# --- Logs / diagnostics data
T = "logs"
a("1667337561393", T, "Exporting printer logs: S series Options > Maintenance > Diagnostics > Save log files to USB (single .zip).", "yes - S series section")
a("1667337559410", T, "Anonymous data sharing on S and Factor series printers.", "yes")

# --- Digital Factory / camera
T = "digital_factory_camera"
a("1667417981433", T, "Cloud features per printer: S series (incl. S5) full features incl. remote start/pause/abort, built-in camera monitoring, queue; min firmware 6.5.2.", "yes - S5 listed")
a("1667417574883", T, "Digital Factory printer management FAQ (camera snapshot every 10 s, firmware).", "yes")
a("000002950", T, "Confirm print removal remotely via DF using the live camera; S3/S5 camera may not see whole plate at lowest position.", "yes - names S3 and S5")
a("1667417603004", T, "Working with connected printers in Cura; S series camera feed refreshes every 10 s.", "yes - S series")
a("1667412693301", T, "Camera view not working in Cura: needs LAN connection / Monitor tab, or use Digital Factory.", "yes - compatible printers (S series has camera)")

# --- Flow sensor
T = "flow_sensor"
a("1667412704163", T, "'Material appears to be empty' message: S series flow sensor inside feeders below the grip wheel detects end-of-filament and under-extrusion.", "yes - S series")

# --- Print cores / identification
T = "print_core_identification"
a("000002903", T, "Print core overview: each core has a PCB with EEPROM storing core type, nozzle size and printing hours; automatic recognition.", "yes - S series uses print cores")
a("1667410778237", T, "Print core troubleshooting (not recognized, clogged, errors).", "yes - '3 series, S series, and Factor 4'")
a("1667417414021", T, "Print core LED colors meaning (blue/orange/white, pulsing).", "yes - S series firmware")
a("1667337922171", T, "Print core and printer compatibility matrix.", "yes")

# --- R1 vs R2
T = "s5_r1_vs_r2"
a("1667337576879", T, "Differences between S5 versions: R1 2018-2020 vs R2 March 2020+; branding, product codes 202253-202258 vs 218251-218256, electronics, IEC 60950-1 vs 62368-1, EMC class B; R1 end of service Oct 1 2023.", "yes - S5-specific")
a("1667417421819", T, "S5 mainboards: R1 Olimex (red) board, part 210213; R2 SOM (green) board, parts 234488/234906; not interchangeable.", "yes - S5-specific")
a("1667337931051", T, "S5R1 product discontinuance (2022) and end of service (Oct 1 2023).", "yes - S5R1")
a("000002883", T, "S3/S5 cannot be upgraded to S7 (print head, flexible plate not compatible).", "yes - names S5")
a("1667337959549", T, "S3 vs S5 comparison: shared parts, EMC class A (early S5) vs class B (2020 S5), S5 PSU 500 W.", "yes - names S5")

# --- Specs-related
T = "specifications_safety"
a("000002952", T, "Dimensional accuracy measured on S5/S7 with ISO/ASTM 52902 parts (+/-0.2 mm, >99%).", "yes - names S5")
a("1667337922159", T, "S series safety and compliance; EC DoC for S5-R1 and S5-R2, cDEKRAus certificate 71-146668, DoSUPU for S5R1/S5R2/Pro Bundle, circuit breaker ratings.", "yes - names S5")
a("000002886", T, "Intended use of S series printers and peripherals.", "yes - names S5")
a("000002897", T, "Electrical safety (hipot) testing of S series incl. S5R1 and S5R2.", "yes - names S5R1/S5R2")
a("000002969", T, "Life expectancy: 5 years at ~1500 printing hours/year.", "yes - names S5")
a("max-part-weight", T, "Maximum part weight on S series and Factor 4.", "yes - S series")
a("s-series-maintenance-kits", T, "S series Maintenance Kits contents.", "yes - S series")
a("1667338543640", T, "Lubricating the glass door hinges with machine oil (yearly).", "yes - S series")
a("000002854", T, "Stuttering display or Air Manager on S3/S5 (orange hot-plate bar at >=60 C).", "yes - names S5")

# --- ER codes not in the done list
T = "error_codes"
for i, note in [
    ("000002895", "yes - S series firmware 8.1.0 feature (24V monitoring)"),
    ("1667338545252", "yes - Pro Bundle (no longer active)"),
    ("1667338543771", "yes - S5 + Material Station"),
    ("1667338543762", "yes - S5 + Material Station"),
    ("1667338543758", "yes - S5 + Material Station"),
    ("1667338543754", "yes - S5 + Material Station"),
    ("1667338543702", "yes - S5 + Material Station"),
    ("1667338543699", "yes - S5/S6/S7/S8 + Material Station"),
    ("1667338543648", "yes - S5 + Material Station"),
    ("1667338543646", "yes - S5 + Material Station"),
    ("1667338538036", "yes - S5 + Material Station"),
    ("1885334237572", "yes - Material Station"),
    ("1667411318805", "yes (print-core printers; article names no model)"),
    ("1667411303733", "yes - 'UltiMaker S5 or S7 in combination with the Material Station'"),
    ("1667410778231", "yes - S5 with Air Manager add-on"),
    ("1667411136262", "yes - S5 with Air Manager add-on"),
    ("1667411295384", "yes - 'S3, S5, and S7' and Factor 4"),
    ("1667411042133", "yes - 'S3, S5, and S7' and Factor 4"),
    ("1667412700787", "yes - 'Ultimaker S-line printer'"),
]:
    a(i, T, "Error article: " + titles.get(i, "?"), note)

S = []
def s(field, value, url, quote, note=""):
    S.append({"field": field, "value": value, "source_url": url, "quote": quote, "note": note})

PP = "https://ultimaker.com/3d-printers/s-series/ultimaker-s5/"
EN = "https://um-support-files.ultimaker.com/manuals/user-manual/S3-%26-S5/Ultimaker%20S3-S5%20-%20User%20manual%20ENv2.4.pdf"
ES = "https://um-support-files.ultimaker.com/manuals/user-manual/S5/ES%20-%20Ultimaker%20S5%20user%20manual%20(2018).pdf"
PB = "https://um-support-files.ultimaker.com/manuals/user-manual/S5-Pro-Bundle/EN-Pro%20Bundle-User%20manual-V2.2.pdf"
KB = "https://support.ultimaker.com/s/article/"
ENn = "EN user manual 'Ultimaker S3 and Ultimaker S5 Installation and user manual EN 01/2020 v2.4' (R2 era), section 2.2 Specifications."
ESn = "ES user manual 'Manual original v1.8 2018' (R1 era), section 2.2 Especificaciones."

s("Build volume", "330 x 240 x 300 mm (13 x 9.4 x 11.8 in)", PP, "330 x 240 x 300 mm (13 x 9.4 x 11.8 inches)", "Same in EN v2.4 manual. Note: KB 1667337959549 (S3 vs S5) says '330 x 240 x 330 mm' - inconsistent, likely a typo.")
s("Layer resolution (general)", "60 - 400 microns", PP, "60 - 400 microns (depending on the print core nozzle size and print profile)", "Current product page; differs from the per-nozzle ranges in the manuals.")
s("Layer resolution per nozzle", "0.25 mm: 150-60 micron; 0.4 mm: 200-20 micron; 0.6 mm: 300-20 micron; 0.8 mm: 600-20 micron", EN, "0.25 mm nozzle: 150 - 60 micron / 0.4 mm nozzle: 200 - 20 micron / 0.6 mm nozzle: 300 - 20 micron / 0.8 mm nozzle: 600 - 20 micron", ENn)
s("Layer resolution per nozzle (Spanish product page)", "0.25 mm: 150-60; 0.4 mm: 200-20; 0.6 mm: 300-20; 0.8 mm: 600-20 micron", "https://ultimaker.com/es/3d-printers/s-series/ultimaker-s5/", "Tobera de 0.25 mm: 150 - 60 micrones / Tobera de 0.4 mm: 200 - 20 micrones / Tobera de 0.6 mm: 300 - 20 micrones / Tobera de 0.8 mm: 600 - 20 micrones", "The Spanish product page gives per-nozzle ranges (matching EN manual v2.4) while the English page gives '60 - 400 microns'. All other values on the ES page match the EN page (29.1 kg, 500 W, < 51 dBA, < 5 minutos, Wi-Fi (2.4 GHz)).")
s("Layer resolution per nozzle (2018)", "0.25 mm: 150-60; 0.4 mm: 200-20; 0.8 mm: 600-20 micron (no 0.6 listed)", ES, "Tobera de 0,25 mm: 150 - 60 micrones / Tobera de 0,4 mm: 200 - 20 micrones / Tobera de 0,8 mm: 600 - 20 micrones", ESn)
s("XYZ resolution", "6.9, 6.9, 2.5 micron", PP, "6.9, 6.9, 2.5 micron", "Identical in EN v2.4 ('6.9, 6.9, 2.5 micron') and ES 2018 ('6,9, 6,9, 2,5 micrones').")
s("Dimensional accuracy (measured)", "+/-0.2 mm, >99% (PLA/Tough PLA, all intents); >99.5% with Engineering intent", KB + "000002952", "Engineering | PLA, Tough PLA | +/- 0.2 mm | More than 99.5%", "Measured on S5 and S7 with ISO/ASTM 52902 parts, Cura 5.5 intent profiles.")
s("Print (build) speed", "< 24 mm3/s (volumetric)", EN, "Build speed ... <24 mm3/s", ENn + " ES 2018: 'Velocidad de impresión < 24 mm3/s'. Current product page gives no print speed.")
s("Travel speed", "NOT FOUND", "", "", "No official UltiMaker source located states a travel speed (mm/s) for the S5.")
s("Nozzle temperature range", "180 - 280 °C", PP, "180 - 280 °C", "ES 2018: 'Temperatura de la tobera 180 - 280 °C'.")
s("Nozzle heat-up time", "< 2 minutes", PP, "< 2 minutes", "ES 2018: 'Tiempo de calentamiento de la tobera < 2 min'.")
s("Build plate temperature range", "20 - 140 °C", EN, "Heated glass build plate (20 - 140 °C)", ENn + " ES 2018: '20 - 140 °C'. Not listed on current product page.")
s("Build plate heat-up time", "< 5 minutes (20 to 60 °C)", PP, "< 5 minutes (from 20 to 60 °C)", "CONFLICT: ES 2018 manual says '< 4 min (de 20 a 60 °C)'.")
s("Build plate heat-up time (2018)", "< 4 min (20 to 60 °C)", ES, "Tiempo de calentamiento de la placa de impresión < 4 min (de 20 a 60 °C)", ESn)
s("Operating sound", "< 51 dBA", PP, "< 51 dBA", "CONFLICT: EN v2.4 manual '< 50 dBA'; ES 2018 manual '50 dBA'; Pro Bundle manual v2.2 '< 51 dBA'.")
s("Operating sound (2020 manual)", "< 50 dBA", EN, "Operating sound ... < 50 dBA", ENn)
s("Operating sound (2018 manual)", "50 dBA", ES, "Sonido en funcionamiento 50 dBA", ESn)
s("Power input voltage", "100 - 240 VAC", EN, "Voltage ... 100 - 240 VAC", ENn + " Not on current product page. Pro Bundle manual also 100 - 240 VAC.")
s("Power input frequency", "50 - 60 Hz", EN, "Frequency ... 50 - 60 Hz", ENn)
s("Maximum power output", "500 W", PP, "Maximum power output ... 500 W", "EN v2.4: 'Max. 500 W'; ES 2018: 'Calificación de alimentación 500 W'; KB 1667337959549: 'the 500 W of the Ultimaker S5'. S5 Pro Bundle (with MS + AM): 'Max. 600 W' (Pro Bundle manual).")
s("Circuit protection", "Breaker <=16 A (220-240 VAC) or <=20 A (100-120 VAC); earthed socket", KB + "1667337922159", "Use a circuit breaker with a current rating not exceeding 16A (for 220-240 VAC circuits) or 20A (for 100-120 VAC circuits)", "S series safety and compliance article.")
s("Operating ambient temperature", "15 - 32 °C (59 - 90 °F)", PP, "15 - 32 °C (59 - 90 °F)", "ES 2018 adds humidity (see next row).")
s("Operating humidity", "10 - 90 % RH non-condensing", ES, "Temperatura ambiental de funcionamiento 15 a 32 °C, 10 a 90 % de humedad relativa sin condensación", ESn + " Only source found; not on current product page or EN v2.4 manual.")
s("Non-operating temperature", "0 - 32 °C (32 - 90 °F)", PP, "0 - 32 °C (32 - 90 °F)", "ES 2018: 'Temperatura sin funcionamiento 0 - 32 °C'.")
s("Outer dimensions without Bowden tubes/spool holder", "495 x 457 x 520 mm (19.5 x 18 x 20.5 in)", EN, "495 x 457 x 520 (19.5 x 18 x 20.5 in)", ENn + " ES 2018 same: 'Dimensiones 495 x 457 x 520 mm'.")
s("Outer dimensions with Bowden tubes and spool holder", "495 x 585 x 780 mm (19.5 x 23 x 30.7 in)", EN, "495 x 585 x 780 (19.5 x 23 x 30.7 in) (inc. Bowden tubes and spool holder)", "Product page: 'Assembled dimensions - The 3D printer's dimensions, including the spool holder. W 495 x D 585 x H 780 mm'.")
s("Net weight", "20.6 kg (45.4 lbs)", EN, "Net weight ... 20.6 kg (45.4 lbs)", ENn + " ES 2018 '20,6 kg'. CONFLICT: current product page says 'Weight - The net weight of the 3D printer. 29.1 kg (64.2 lbs)' (close to the 2018 shipping weight). KB 1667411045653: 'total weight of the printer, including materials, is up to ~25 kg (55 lbs)'.")
s("Net weight (product page)", "29.1 kg (64.2 lbs)", PP, "Weight ... The net weight of the 3D printer. 29.1 kg (64.2 lbs)", "Conflicts with manuals (20.6 kg). Treat with caution.")
s("Shipping weight", "29 kg", ES, "Peso de transporte 29 kg", ESn + " Only source found.")
s("Shipping box dimensions", "650 x 600 x 700 mm", ES, "Dimensiones de la caja de embalaje 650 x 600 x 700 mm", ESn)
s("S5 Pro Bundle dimensions / weight", "495 x 500 x 1197 mm; 42 kg", PB, "495 x 500 x 1197 (19.5 x 19.5 x 47.1 in) ... 42 kg (92.6 lbs)", "Pro Bundle manual EN 08/2020 v2.2 (printer + Material Station + Air Manager).")
s("Supported file types (Cura input)", "STL, OBJ, X3D, 3MF, BMP, GIF, JPG, PNG", PP, "UltiMaker Cura: STL, OBJ, X3D, 3MF, BMP, GIF, JPG, PNG", "ES 2018 identical.")
s("Printable file formats", "G, GCODE, GCODE.gz, UFP", PP, "Printable formats: G, GCODE, GCODE.gz, UFP", "ES 2018: 'Formatos imprimibles: G, GCODE, GCODE.gz, UFP'.")
s("Display", "4.7-inch (11.9 cm) color touchscreen", PP, "4.7-inch (11.9 cm) color touchscreen", "ES 2018: 'Pantalla táctil en color de 4,7 pulgadas (11,9 cm)'.")
s("Display languages", "EN, NL, FR, DE, IT, JA, KO, PT, RU, ES, ZH-Hans", PP, "Supported languages: English, Dutch, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish, Simplified Chinese.", "")
s("Connectivity", "Wi-Fi (2.4 GHz), Ethernet, USB", PP, "Wi-Fi (2.4 GHz), Ethernet, USB", "EN v2.4: 'Wi-Fi, LAN, USB port'; ES 2018: 'Wifi, LAN, puerto USB'. 2.4 GHz band appears only on the product page.")
s("Feeder type", "Dual-geared feeder, reinforced for composite materials", PP, "Dual-geared feeder, reinforced for composite materials", "ES 2018: 'Doble engranaje, resistente a la abrasión (preparado para materiales compuestos)'. Product page tooltip text mentions the S7 (copy error on page).")
s("Build plate type", "Heated glass build plate", EN, "Heated glass build plate (20 - 140 °C)", "Product page: 'Build plate - Glass build plate'. ES 2018 also lists 'Placa de impresión de aluminio calefactada (disponible en otoño de 2018)'.")
s("Build plate leveling", "Advanced active leveling (capacitive sensor in print head)", PP, "The print head's capacitive sensor scans the build plate at multiple points and compensates for any Z-axis offset by adjusting the height of your print's first layers. Advanced active leveling", "ES 2018: 'Nivelación activa'.")
s("Nozzle diameters", "0.25, 0.4, 0.6, 0.8 mm", PP, "0.25 mm, 0.4 mm, 0.6 mm, 0.8 mm", "Ships with two AA 0.4 and one BB 0.4 print core (product page). EN v2.4: '0.4 mm (included) 0.25 mm, 0.6 mm, 0.8 mm (sold separately)'. ES 2018: '0,25 mm, 0,4 mm, 0,8 mm'.")
s("Filament diameter", "2.85 mm", PP, "Compatible filament diameter ... 2.85 mm", "EN v2.4 and ES 2018 also 2.85 mm.")
s("Print technology", "FDM / FFF", PP, "Fused Deposition Modeling (FDM)", "Manuals: 'Fused filament fabrication (FFF)'.")
s("Print head", "Dual extrusion, auto-nozzle lifting, swappable print cores", PP, "Dual extrusion print head with an auto-nozzle lifting system, swappable print cores.", "")
s("Material recognition", "NFC (spool holder NFC reader)", KB + "1667411045653", "The spool holder has an NFC reader to automatically detect which UltiMaker materials are installed on the printer.", "ES 2018: 'Reconocimiento automático con escáner NFC'.")
s("Camera / monitoring", "Built-in camera (live view via Cura / Digital Factory)", ES, "Supervisión: Cámara en directo (visualización desde el escritorio o a través de aplicación)", ESn + " Confirmed by firmware 5.7.3 notes (KB 1667410781982: 'Ultimaker S3 and S5 - Camera stream in Digital Factory') and KB 000002950.")
s("Certifications", "CE, FCC, VPAT, RoHS, REACH, CB, BIS, KC, PSE, RCM, SRRC, MIC, NCC, Safe unattended professional use", PP, "CE, FCC, VPAT, RoHS, REACH, CB, BIS, KC, PSE, RCM, SRRC, MIC, NCC, Safe unattended professional use", "KB 1667337922159 provides separate EC DoCs for 'UltiMaker S5-R2 and (optional) Air Manager' and 'UltiMaker S5-R1 (2018-2020)', cDEKRAus certificate 71-146668, and DoSUPU for S5R1, S5R2 and S5 Pro Bundle.")
s("Safety standard R1 vs R2", "R1: IEC 60950-1; R2: IEC 62368-1", KB + "1667337576879", "the 2018 version, or the UltiMaker S5R1, conforms to safety standard IEC 60950-1, and the 2020 version, or UltiMaker S5R2, to IEC 62368-1", "")
s("EMC class R1 vs R2", "R1: class A; R2: class B", KB + "1667337959549", "The Ultimaker S5 was initially launched as an EMC class A device. In March 2020, a revised version of the Ultimaker S5 was released to the market which improved compliance with EMC, and ensured that the Ultimaker S5 was also EMC class B compliant.", "")
s("Door sensor", "NOT CONFIRMED", "", "", "No official source found stating whether the S5 has a door sensor. Indirect: S series display menu article (S3/S5/S7) lists a Flow sensor toggle but no door-sensor setting; PIN code article mentions 'door sensor' generically for S series and Factor 4.")
s("Warranty", "12 months", EN, "Warranty period ... 12 months", ENn + " Country terms in KB 1667337922163.")
s("Life expectancy", "5 years at ~1500 printing h/year (7500 h)", KB + "000002969", "UltiMaker S series printers have an expected lifetime of 5 years, based on an average of 1500 printing hours per year (7500 operating hours total).", "")
s("Latest firmware S5 R1", "9.0.3 (Latest), 9.0.2 (Stable); no further updates", KB + "1667337928766", "The most recent firmware versions for the UltiMaker S5 R1 are 9.0.3 (Latest) and 9.0.2 (Stable)", "Article already in corpus; values as of fetch 2026-12-03.")
s("Latest firmware S5 R2", "9.0.5 (Latest, 9 Jul 2026), 9.0.3 (Stable)", KB + "1667337928766", "for the S5 R2 are 9.0.5 (Latest) and 9.0.3 (Stable)", "Release notes: KB 1667410781982.")

json.dump({"generated": "2026-12-03", "articles": A, "specs": S}, open(os.path.join(R, "official.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(A), "articles;", len(S), "specs;", sum(1 for x in A if x["title"] == "?"), "missing titles")
