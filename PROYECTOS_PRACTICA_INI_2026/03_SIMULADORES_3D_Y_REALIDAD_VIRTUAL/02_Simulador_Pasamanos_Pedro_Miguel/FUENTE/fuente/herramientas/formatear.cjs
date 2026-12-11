const ts=require('C:/Users/FABLAB/AppData/Local/Programs/Microsoft VS Code/2a59476c9b/resources/app/extensions/node_modules/typescript');
const fs=require('fs');
const src=fs.readFileSync(process.argv[2],'utf8');
const sf=ts.createSourceFile('a.js',src,ts.ScriptTarget.Latest,false,ts.ScriptKind.JS);
const p=ts.createPrinter({newLine:ts.NewLineKind.LineFeed,removeComments:false});
fs.writeFileSync(process.argv[3],p.printFile(sf));
