import subprocess, sys, os
exec(open("depurar.py", encoding="utf-8").read().split("lin = declaraciones")[0])
lin = declaraciones(CONV)
pre = "; ".join(st[:4])
pr = [
 'Concat(ForAll(colOfiTk2 As r, With({zan: ForAll(Sequence(If(r.Tag && !r.Cierra, r.DA - Max(r.D, 0), 0)) As L, Last(Filter(colOfiTk2, I < r.I && Tag && !Cierra && !Sola && DA = L.Value)))}, r.Nom & ":" & CountRows(zan))), Value, ",")',
 'Concat(ForAll(colOfiTk2 As r, With({zan: ForAll(Sequence(If(r.Tag && !r.Cierra, r.DA - Max(r.D, 0), 0)) As L, Last(Filter(colOfiTk2, I < r.I && Tag && !Cierra && !Sola && DA = L.Value)))}, r.Nom & ":" & Lower(Trim(Coalesce(r.Fill, Last(Filter(zan, !IsBlank(Fill))).Fill, "#000000"))))), Value, ",")',
 'Concat(ForAll(Filter(colOfiTk2, Nom = "rect" && !Cierra) As r, Concatenate(" x=", Text(Round(Coalesce(Value(First(MatchAll(r.AX, "[\-+]?[0-9]+\.?[0-9]*|[\-+]?\.[0-9]+")).FullMatch, "en-US"), 0) * gblOfiCaja.F + gblOfiCaja.TX, 2), "0.##", "en-US"))), Value, ",")',
 'Concat(ForAll(Filter(colOfiTk2, Nom = "text" && !Cierra) As r, Concat(MatchAll(Coalesce(r.AX, "0"), "[\-+]?[0-9]+\.?[0-9]*|[\-+]?\.[0-9]+"), Text(Round(Value(FullMatch, "en-US") * gblOfiCaja.F + gblOfiCaja.TX, 2), "0.##", "en-US"), " ")), Value, ",")',
 'Concat(ForAll(Filter(colOfiTk2, Nom = "text" && !Cierra) As r, Concat(MatchAll(r.ATr, "(?<f>matrix|translate|scale|rotate|skewX|skewY)\s*\((?<p>[^)]*)\)") As m, m.f & "/" & m.p, " ")), Value, ",")',
 'Concat(ForAll(Filter(colOfiTk2, Nom = "text" && !Cierra) As r, With({zn: MatchAll("1 0 0 1 18.7 46.3", "[\-+]?[0-9.]+[eE][\-+]?[0-9]+|[\-+]?[0-9]+\.?[0-9]*|[\-+]?\.[0-9]+")}, With({n2: If(CountRows(zn) >= 2, Value(Index(zn, 2).FullMatch, "en-US"), Blank())}, Text(Coalesce(n2, 0))))), Value, ",")',
 'Concat(ForAll(Filter(colOfiTk2, Nom = "rect" && !Cierra) As r, If(IsMatch(Coalesce(r.AFs, ""), "^[0-9.]+(px|pt)?$"), "a", "b")), Value, ",")',
]
for p in pr:
    lin.append(pre + "; " + p)
open("dep2.txt", "w", encoding="utf-8").write("\n".join(lin) + "\n")
r = subprocess.run(["dotnet", MUT, "dep2.txt"], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "MAXDEPTH": "50"})
for l in r.stdout.splitlines(): print(l[:500])
