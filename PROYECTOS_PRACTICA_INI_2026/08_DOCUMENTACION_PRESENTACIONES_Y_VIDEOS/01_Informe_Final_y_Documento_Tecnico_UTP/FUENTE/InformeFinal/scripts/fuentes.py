# -*- coding: utf-8 -*-
"""Fuentes bibliográficas (formato de Word, estilo IEEE) para el informe final y el documento técnico."""
import uuid
from xml.sax.saxutils import escape

ACC_OCT = ("2026", "octubre", "23")
ACC_DIC = ("2026", "diciembre", "3")


def web(tag, autor, titulo, sitio, anio, url, acceso=ACC_DIC, persona=None, mes=None, dia=None):
    return dict(tag=tag, tipo="InternetSite", corp=autor, persona=persona, Title=titulo, InternetSiteTitle=sitio,
                Year=anio, Month=mes, Day=dia, URL=url, acceso=acceso)


def libro(tag, personas, titulo, anio, ciudad, editorial, edicion=None):
    return dict(tag=tag, tipo="Book", personas=personas, Title=titulo, Year=anio, City=ciudad, Publisher=editorial,
                Edition=edicion)


def revista(tag, personas, titulo, revista_, anio, volumen, numero, paginas):
    return dict(tag=tag, tipo="JournalArticle", personas=personas, Title=titulo, JournalName=revista_, Year=anio,
                Volume=volumen, Issue=numero, Pages=paginas)


def congreso(tag, personas, titulo, conferencia, anio, paginas, ciudad=None, editorial=None):
    return dict(tag=tag, tipo="ConferenceProceedings", personas=personas, Title=titulo, ConferenceName=conferencia,
                Year=anio, Pages=paginas, City=ciudad, Publisher=editorial)


def norma(tag, corp, titulo, anio, ciudad, editorial, url=None, acceso=ACC_DIC):
    return dict(tag=tag, tipo="Report", corp=corp, Title=titulo, Year=anio, City=ciudad, Publisher=editorial,
                URL=url, acceso=acceso if url else None)


MS = "Microsoft"
ML = "Microsoft Learn"
ACP = "Autoridad del Canal de Panamá"

FUENTES = [
    # ---------------------------------------------------------------- institucionales
    web("ACP_Org", ACP, "Sobre la Organización", "pancanal.com", "2026", "https://pancanal.com/sobre-la-organizacion/", ACC_OCT),
    web("ACP_Hist", ACP, "Conoce la historia del Canal de Panamá", "pancanal.com", "2026", "https://pancanal.com/conoce-la-historia-del-canal-de-panama/", ACC_OCT),
    web("ACP_15", ACP, "El Canal cumple 15 años en manos panameñas", "pancanal.com", "2014", "https://pancanal.com/el-canal-cumple-15-anos-en-manos-panamenas/", ACC_OCT, mes="diciembre", dia="31"),
    web("ACP_20", ACP, "Panamá celebra 20 años de la transferencia del Canal con izada de la bandera", "pancanal.com", "2019", "https://pancanal.com/panama-celebra-20-anos-de-la-transferencia-del-canal-con-izada-de-la-bandera/", ACC_OCT, mes="diciembre", dia="31"),
    web("ACP_Organigrama", ACP, "Organigrama", "pancanal.com", "2026", "https://pancanal.com/organigrama/", ACC_OCT),
    norma("UTP_Reglamento", "Facultad de Ingeniería de Sistemas Computacionales", "Reglamento para la inscripción, asesoría y sustentación de los trabajos de graduación", "2018", "Panamá", "Universidad Tecnológica de Panamá"),
    # ---------------------------------------------------------------- conceptos (anteproyecto)
    web("RedHat23", "Red Hat", "La automatización: qué es, tipos y ventajas", "redhat.com", "2023", "https://www.redhat.com/es/topics/automation"),
    web("Angulo25", None, "Explorar antes de construir: la importancia del levantamiento de requerimientos", "Nexcol", "2025", "https://nexcol.co/explorar-antes-de-construir-la-importancia-del-levantamiento-de-requerimientos/", persona=("Angulo", "John")),
    web("Gurnov25", None, "What is Iterative and Incremental Development?", "Wrike", "2025", "https://www.wrike.com/project-management-guide/faq/what-is-iterative-incremental-development/", persona=("Gurnov", "Artem")),
    web("Keyence26", "Keyence", "Principios de trazabilidad", "keyence.com.mx", "2026", "https://www.keyence.com.mx/ss/products/marking/traceability/basic_about.jsp"),
    web("AWS26", "Amazon Web Services", "¿Qué es Python?", "aws.amazon.com", "2026", "https://aws.amazon.com/es/what-is/python/"),
    web("Atlassian26", "Atlassian", "La importancia de la documentación (porque es mucho más que un mero formalismo)", "atlassian.com", "2026", "https://www.atlassian.com/es/work-management/knowledge-sharing/documentation/importance-of-documentation"),
    web("Puigdollers22", None, "La importancia de la escalabilidad en la transformación digital", "Tflowlab", "2022", "https://tflowlab.com/importancia-escalabilidad-transformacion-digital/", persona=("Puigdollers", "Oscar")),
    web("GrupoActive26", "Grupo Active", "¿Qué es Power Platform?", "grupoactive.es", "2026", "https://grupoactive.es/es/software/microsoft-power-platform/que-es-power-platform"),
    web("Pinnacle25", "Pinnacle Infotech", "AutoCAD: What is it For, and Why is it Important?", "pinnacleinfotech.com", "2025", "https://pinnacleinfotech.com/what-is-autocad/"),
    web("Angeli18", None, "¿Qué es el mapeo de procesos AS IS/TO BE?", "Neomind", "2018", "https://www.neomind.com.br/es/blog/que-es-el-mapeo-de-procesos-as-is-to-be/", persona=("Angeli", "Jéssica")),
    # ---------------------------------------------------------------- libros y artículos de ingeniería
    libro("Sommerville16", [("Sommerville", "Ian")], "Software Engineering", "2016", "Boston", "Pearson", "10"),
    libro("Pressman20", [("Pressman", "Roger S."), ("Maxim", "Bruce R.")], "Software Engineering: A Practitioner's Approach", "2020", "Nueva York", "McGraw-Hill Education", "9"),
    revista("LarmanBasili03", [("Larman", "Craig"), ("Basili", "Victor R.")], "Iterative and incremental development: A brief history", "Computer", "2003", "36", "6", "47-56"),
    libro("Dumas18", [("Dumas", "Marlon"), ("La Rosa", "Marcello"), ("Mendling", "Jan"), ("Reijers", "Hajo A.")], "Fundamentals of Business Process Management", "2018", "Berlín", "Springer", "2"),
    libro("Wiegers13", [("Wiegers", "Karl"), ("Beatty", "Joy")], "Software Requirements", "2013", "Redmond", "Microsoft Press", "3"),
    norma("OMG_BPMN", "Object Management Group", "Business Process Model and Notation (BPMN), Version 2.0.2", "2014", "Needham", "Object Management Group", "https://www.omg.org/spec/BPMN/2.0.2/"),
    norma("ISO25010", "International Organization for Standardization", "ISO/IEC 25010:2023 Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model", "2023", "Ginebra", "ISO"),
    libro("Elmasri16", [("Elmasri", "Ramez"), ("Navathe", "Shamkant B.")], "Fundamentals of Database Systems", "2016", "Hoboken", "Pearson", "7"),
    revista("Chen76", [("Chen", "Peter Pin-Shan")], "The entity-relationship model: Toward a unified view of data", "ACM Transactions on Database Systems", "1976", "1", "1", "9-36"),
    revista("Davis89", [("Davis", "Fred D.")], "Perceived usefulness, perceived ease of use, and user acceptance of information technology", "MIS Quarterly", "1989", "13", "3", "319-340"),
    libro("Nielsen93", [("Nielsen", "Jakob")], "Usability Engineering", "1993", "San Diego", "Academic Press"),
    # ---------------------------------------------------------------- Microsoft
    web("MS_PA", MS, "Explorar la página principal de Power Automate", ML, "2026", "https://learn.microsoft.com/es-es/power-automate/getting-started", ACC_OCT),
    web("MS_Canvas", MS, "Guía completa para desarrollar aplicaciones de lienzo", ML, "2026", "https://learn.microsoft.com/es-es/power-apps/maker/canvas-apps/getting-started", ACC_OCT),
    web("MS_DataSources", MS, "Comprender los orígenes de datos para las aplicaciones de lienzo", ML, "2026", "https://learn.microsoft.com/es-es/power-apps/maker/canvas-apps/working-with-data-sources", ACC_OCT),
    web("MS_PowerFx", MS, "Información general de Microsoft Power Fx", ML, "2026", "https://learn.microsoft.com/es-es/power-platform/power-fx/overview"),
    web("MS_Delegation", MS, "Comprender la delegación en una aplicación de lienzo", ML, "2026", "https://learn.microsoft.com/es-es/power-apps/maker/canvas-apps/delegation-overview"),
    web("MS_Graph", MS, "Información general de Microsoft Graph", ML, "2026", "https://learn.microsoft.com/es-es/graph/overview", ACC_OCT),
    web("MS_Shift", MS, "Tipo de recurso shift", ML, "2026", "https://learn.microsoft.com/es-es/graph/api/resources/shift?view=graph-rest-1.0", ACC_OCT),
    web("MS_TimeCard", MS, "Tipo de recurso timeCard", ML, "2026", "https://learn.microsoft.com/es-es/graph/api/resources/timecard?view=graph-rest-1.0", ACC_OCT),
    web("MS_OfficeScripts", MS, "Scripts de Office en Excel", ML, "2026", "https://learn.microsoft.com/es-es/office/dev/scripts/overview/excel", ACC_OCT),
    web("MS_OSPA", MS, "Ejecución de scripts de Office con Power Automate", ML, "2026", "https://learn.microsoft.com/es-es/office/dev/scripts/develop/power-automate-integration"),
    web("MS_Adaptive", MS, "Descripción general de las tarjetas adaptables para Microsoft Teams", ML, "2026", "https://learn.microsoft.com/es-es/power-automate/overview-adaptive-cards", ACC_OCT),
    web("MS_SPREST", MS, "Introducción al servicio REST de SharePoint", ML, "2026", "https://learn.microsoft.com/es-es/sharepoint/dev/sp-add-ins/get-to-know-the-sharepoint-rest-service", ACC_OCT),
    web("MS_Adobe", MS, "Servicios de Adobe PDF (conector)", ML, "2026", "https://learn.microsoft.com/es-es/connectors/adobepdftools/", ACC_OCT),
    web("MS_PowerBI", MS, "¿Qué es Power BI?", ML, "2026", "https://learn.microsoft.com/es-es/power-bi/fundamentals/power-bi-overview", ACC_OCT),
    web("MS_ErrHandling", MS, "Gestionar errores y excepciones en Azure Logic Apps", ML, "2026", "https://learn.microsoft.com/es-es/azure/logic-apps/error-exception-handling", ACC_OCT),
    web("MS_ExcelConn", MS, "Excel Online (Business) (conector)", ML, "2026", "https://learn.microsoft.com/es-es/connectors/excelonlinebusiness/"),
    web("MS_SPConn", MS, "SharePoint (conector)", ML, "2026", "https://learn.microsoft.com/es-es/connectors/sharepointonline/"),
    web("MS_MailConn", MS, "Mail (conector)", ML, "2026", "https://learn.microsoft.com/es-es/connectors/sendmail/"),
    web("MS_HTTP", MS, "Llamar a puntos de conexión de servicio mediante HTTP o HTTPS desde Azure Logic Apps", ML, "2026", "https://learn.microsoft.com/es-es/azure/connectors/connectors-native-http"),
    web("MS_Limits", MS, "Límites de automatización, flujos programados e instantáneos", ML, "2026", "https://learn.microsoft.com/es-es/power-automate/limits-and-config"),
    web("MS_Environments", MS, "Información general de los entornos de Power Platform", ML, "2026", "https://learn.microsoft.com/es-es/power-platform/admin/environments-overview"),
    web("MS_ALM", MS, "Información general sobre la administración del ciclo de vida de las aplicaciones con Microsoft Power Platform", ML, "2026", "https://learn.microsoft.com/es-es/power-platform/alm/overview-alm"),
    web("MS_PAC", MS, "Microsoft Power Platform CLI", ML, "2026", "https://learn.microsoft.com/es-es/power-platform/developer/cli/introduction"),
    web("MS_FlowREST", MS, "Trabajar con flujos de nube mediante código", ML, "2026", "https://learn.microsoft.com/es-es/power-automate/manage-flows-with-code"),
    web("MS_Users", MS, "Office 365 Users (conector)", ML, "2026", "https://learn.microsoft.com/es-es/connectors/office365users/"),
    web("MS_Teams", MS, "Microsoft Teams (conector)", ML, "2026", "https://learn.microsoft.com/es-es/connectors/teams/"),
    web("MS_SPLists", MS, "Introducción a las listas en SharePoint", "Soporte técnico de Microsoft", "2026", "https://support.microsoft.com/es-es/office/introducci%C3%B3n-a-las-listas-0a1c3ace-def0-44af-b225-cfa8d92c52d7"),
    web("W3C_SVG", "World Wide Web Consortium", "Scalable Vector Graphics (SVG) 1.1 (Second Edition)", "w3.org", "2011", "https://www.w3.org/TR/SVG11/"),
    web("Autodesk_DXF", "Autodesk", "DXF Reference", "help.autodesk.com", "2024", "https://help.autodesk.com/view/OARX/2024/ENU/?guid=GUID-235B22E0-A567-4CF6-92D3-38A2306D73F3"),
    # ---------------------------------------------------------------- Python y visión artificial
    web("Python", "Python Software Foundation", "Python 3 documentation", "docs.python.org", "2026", "https://docs.python.org/3/"),
    web("PyMuPDF", "Artifex Software", "PyMuPDF documentation", "pymupdf.readthedocs.io", "2026", "https://pymupdf.readthedocs.io/en/latest/"),
    web("PyInstaller", "PyInstaller Development Team", "PyInstaller Manual", "pyinstaller.org", "2026", "https://pyinstaller.org/en/stable/"),
    libro("Szeliski22", [("Szeliski", "Richard")], "Computer Vision: Algorithms and Applications", "2022", "Cham", "Springer", "2"),
    libro("Goodfellow16", [("Goodfellow", "Ian"), ("Bengio", "Yoshua"), ("Courville", "Aaron")], "Deep Learning", "2016", "Cambridge", "MIT Press"),
    revista("LeCun98", [("LeCun", "Yann"), ("Bottou", "Léon"), ("Bengio", "Yoshua"), ("Haffner", "Patrick")], "Gradient-based learning applied to document recognition", "Proceedings of the IEEE", "1998", "86", "11", "2278-2324"),
    congreso("Smith07", [("Smith", "Ray")], "An overview of the Tesseract OCR engine", "Ninth International Conference on Document Analysis and Recognition (ICDAR 2007)", "2007", "629-633", "Curitiba", "IEEE"),
    revista("Bradski00", [("Bradski", "Gary")], "The OpenCV Library", "Dr. Dobb's Journal of Software Tools", "2000", "25", "11", "120-125"),
    revista("Harris20", [("Harris", "Charles R."), ("Millman", "K. Jarrod"), ("van der Walt", "Stéfan J."), ("et al.", "")], "Array programming with NumPy", "Nature", "2020", "585", "7825", "357-362"),
    norma("ISO7200", "International Organization for Standardization", "ISO 7200:2004 Technical product documentation — Data fields in title blocks and document headers", "2004", "Ginebra", "ISO"),
    norma("ISO129", "International Organization for Standardization", "ISO 129-1:2018 Technical product documentation (TPD) — Presentation of dimensions and tolerances — Part 1: General principles", "2018", "Ginebra", "ISO"),
    norma("ASME_Y145", "American Society of Mechanical Engineers", "ASME Y14.5-2018 Dimensioning and Tolerancing", "2019", "Nueva York", "ASME"),
    norma("ISO286", "International Organization for Standardization", "ISO 286-1:2010 Geometrical product specifications (GPS) — ISO code system for tolerances on linear sizes — Part 1: Basis of tolerances, deviations and fits", "2010", "Ginebra", "ISO"),
    norma("ACP_Guia", ACP, "Guía para el desarrollo de planos (documento interno)", "2025", "Panamá", ACP),
    web("Qt_PySide6", "The Qt Company", "Qt for Python (PySide6) documentation", "doc.qt.io", "2026", "https://doc.qt.io/qtforpython-6/"),
    web("OpenCV_Docs", "OpenCV team", "OpenCV 4.x documentation", "docs.opencv.org", "2026", "https://docs.opencv.org/4.x/"),
    web("ONNX", "ONNX Project", "Open Neural Network Exchange (ONNX)", "onnx.ai", "2026", "https://onnx.ai/"),
    web("WinOCR", MS, "Windows.Media.Ocr Namespace", ML, "2026", "https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr"),
    web("InnoSetup", "JRSoftware", "Inno Setup", "jrsoftware.org", "2026", "https://jrsoftware.org/isinfo.php"),
    web("SQLite", "SQLite Consortium", "About SQLite", "sqlite.org", "2026", "https://www.sqlite.org/about.html"),
    web("openpyxl", "openpyxl contributors", "openpyxl - A Python library to read/write Excel 2010 xlsx/xlsm files", "openpyxl.readthedocs.io", "2026", "https://openpyxl.readthedocs.io/en/stable/"),
    congreso("Paszke19", [("Paszke", "Adam"), ("Gross", "Sam"), ("Massa", "Francisco"), ("et al.", "")], "PyTorch: An imperative style, high-performance deep learning library", "Advances in Neural Information Processing Systems 32 (NeurIPS 2019)", "2019", "8024-8035", "Vancouver", "Curran Associates"),
    revista("Zhou19", [("Zhou", "Xingyi"), ("Wang", "Dequan"), ("Krähenbühl", "Philipp")], "Objects as points", "arXiv preprint arXiv:1904.07850", "2019", "", "", ""),
    congreso("Lin17FPN", [("Lin", "Tsung-Yi"), ("Dollár", "Piotr"), ("Girshick", "Ross"), ("He", "Kaiming"), ("Hariharan", "Bharath"), ("Belongie", "Serge")], "Feature pyramid networks for object detection", "IEEE Conference on Computer Vision and Pattern Recognition (CVPR)", "2017", "2117-2125", "Honolulu", "IEEE"),
    congreso("Lin17Focal", [("Lin", "Tsung-Yi"), ("Goyal", "Priya"), ("Girshick", "Ross"), ("He", "Kaiming"), ("Dollár", "Piotr")], "Focal loss for dense object detection", "IEEE International Conference on Computer Vision (ICCV)", "2017", "2980-2988", "Venecia", "IEEE"),
    congreso("Loshchilov19", [("Loshchilov", "Ilya"), ("Hutter", "Frank")], "Decoupled weight decay regularization", "International Conference on Learning Representations (ICLR)", "2019", "", "Nueva Orleans", ""),
    revista("Otsu79", [("Otsu", "Nobuyuki")], "A threshold selection method from gray-level histograms", "IEEE Transactions on Systems, Man, and Cybernetics", "1979", "9", "1", "62-66"),
]

POR_TAG = {f["tag"]: f for f in FUENTES}


def _autor(f):
    if f.get("personas"):
        lista = "".join(f"<b:Person><b:Last>{escape(a)}</b:Last>" + (f"<b:First>{escape(n)}</b:First>" if n else "") + "</b:Person>"
                        for a, n in f["personas"])
        return f"<b:Author><b:Author><b:NameList>{lista}</b:NameList></b:Author></b:Author>"
    if f.get("persona"):
        a, n = f["persona"]
        return (f"<b:Author><b:Author><b:NameList><b:Person><b:Last>{escape(a)}</b:Last><b:First>{escape(n)}</b:First>"
                "</b:Person></b:NameList></b:Author></b:Author>")
    if f.get("corp"):
        return f"<b:Author><b:Author><b:Corporate>{escape(f['corp'])}</b:Corporate></b:Author></b:Author>"
    return ""


def xml_fuentes(tags_usados=None, orden=None):
    """Devuelve customXml/item1.xml con todas las fuentes (Word muestra en la bibliografía solo las citadas)."""
    partes = []
    for k, f in enumerate(FUENTES, 1):
        if tags_usados is not None and f["tag"] not in tags_usados:
            continue
        campos = ""
        for c in ("Title", "InternetSiteTitle", "JournalName", "ConferenceName", "Year", "Month", "Day", "City",
                  "Publisher", "Edition", "Volume", "Issue", "Pages", "URL"):
            v = f.get(c)
            if v:
                campos += f"<b:{c}>{escape(v)}</b:{c}>"
        if f.get("acceso"):
            y, m, d = f["acceso"]
            campos += f"<b:YearAccessed>{y}</b:YearAccessed><b:MonthAccessed>{m}</b:MonthAccessed><b:DayAccessed>{d}</b:DayAccessed>"
        guid = "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, "fumarola-" + f["tag"])).upper() + "}"
        partes.append(f"<b:Source><b:Tag>{f['tag']}</b:Tag><b:SourceType>{f['tipo']}</b:SourceType><b:Guid>{guid}</b:Guid>"
                      f"<b:LCID>3082</b:LCID>{_autor(f)}{campos}<b:RefOrder>{k}</b:RefOrder></b:Source>")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>'
            '<b:Sources xmlns:b="http://schemas.openxmlformats.org/officeDocument/2006/bibliography" '
            'xmlns="http://schemas.openxmlformats.org/officeDocument/2006/bibliography" '
            'SelectedStyle="\\IEEE2006OfficeOnline.xsl" StyleName="IEEE" Version="2006">' + "".join(partes) + "</b:Sources>")
