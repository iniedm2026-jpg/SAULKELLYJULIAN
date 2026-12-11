E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"; [ -f "$E" ] || E="/c/Program Files/Microsoft/Edge/Application/msedge.exe"
"$E" --headless=new --disable-gpu --user-data-dir='D:\ClaudeTemp\Entregables\manual\perfil_headless' --no-pdf-header-footer --print-to-pdf='D:\ClaudeTemp\Entregables\manual\Manual_nuevo.pdf' 'file:///D:/ClaudeTemp/Entregables/manual/manual.html' 2>/dev/null
py -c "
import fitz
d=fitz.open('Manual_nuevo.pdf'); print('paginas',d.page_count)
for i,p in enumerate(d):
    t=p.get_text()
    if 'Contenido' in t: continue
    for k in ['2. Vista general','2.2 B','2.3 Comentarios','3. Registrar','4. Detalle','5. Responsable','8. Preguntas']:
        if k in t: print(i+1,k.encode('ascii','replace').decode())
"
