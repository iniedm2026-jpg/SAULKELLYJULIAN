import sys, glob, os
import xml.etree.ElementTree as ET
ns={'m':'http://www.ultimaker.com/material'}
for f in sorted(glob.glob(os.path.join(sys.argv[1],'*.fdm_material'))):
    r=ET.parse(f).getroot()
    md=r.find('m:metadata',ns)
    name=md.find('m:name',ns); brand=name.find('m:brand',ns).text; mat=name.find('m:material',ns).text
    ver=md.find('m:version',ns).text if md.find('m:version',ns) is not None else ''
    st=r.find('m:settings',ns)
    g={s.get('key'):s.text for s in st.findall('m:setting',ns) if s.text}
    out=[f"== {os.path.basename(f)} | {brand} {mat} v{ver} | print {g.get('print temperature')} bed {g.get('heated bed temperature')} standby {g.get('standby temperature')} vol {g.get('build volume temperature')} cool {g.get('print cooling')}"]
    found=False
    for mach in st.findall('m:machine',ns):
        ids=[m.get('product') for m in mach.findall('m:machine_identifier',ns)]
        if not any(i in ('Ultimaker S5',) for i in ids): continue
        found=True
        mg={s.get('key'):s.text for s in mach.findall('m:setting',ns)}
        out.append(f"   S5 machine ids={ids} settings={ {k:v for k,v in mg.items() if k in ('print temperature','heated bed temperature','standby temperature','hardware compatible','build volume temperature','print cooling')} }")
        for h in mach.findall('m:hotend',ns):
            hg={s.get('key'):s.text for s in h.findall('m:setting',ns)}
            keep={k:v for k,v in hg.items() if k in ('hardware compatible','hardware recommended','print temperature','heated bed temperature','standby temperature')}
            out.append(f"     hotend {h.get('id')}: {keep}")
        for b in mach.findall('m:buildplate',ns):
            bg={s.get('key'):s.text for s in b.findall('m:setting',ns)}
            out.append(f"     buildplate {b.get('id')}: {bg}")
    if not found: out.append('   (no S5 machine section)')
    print('\n'.join(out))
