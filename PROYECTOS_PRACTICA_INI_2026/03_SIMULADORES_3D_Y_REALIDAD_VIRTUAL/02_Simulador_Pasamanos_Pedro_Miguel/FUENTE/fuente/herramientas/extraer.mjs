import fs from 'fs'; import path from 'path';
const [,, src, out] = process.argv;
const s = fs.readFileSync(src,'utf8');
fs.mkdirSync(out,{recursive:true});
// style
const st = s.indexOf('<style>'); const se = s.indexOf('</style>', st);
fs.writeFileSync(path.join(out,'style.css'), s.slice(st+7, se));
// assets
const re=/<script type="application\/octet-stream" id="(asset-\d+)" data-path="([^"]+)" data-type="([^"]+)">/g; let m; const list=[];
while((m=re.exec(s))){ const end=s.indexOf('</script>', re.lastIndex); const b64=s.slice(re.lastIndex,end).trim(); const p=path.join(out,'assets',m[2]); fs.mkdirSync(path.dirname(p),{recursive:true}); fs.writeFileSync(p, Buffer.from(b64,'base64')); list.push({id:m[1],path:m[2],type:m[3]}); }
fs.writeFileSync(path.join(out,'assets.json'), JSON.stringify(list,null,1));
const k = s.indexOf('<script type="module">'); const ke = s.lastIndexOf('</script>');
fs.writeFileSync(path.join(out,'app.js'), s.slice(k+'<script type="module">'.length, ke));
fs.writeFileSync(path.join(out,'loader.html'), s.slice(s.indexOf('<script>'), s.indexOf('</script>', s.indexOf('<script>'))+9));
console.log(list.length);
