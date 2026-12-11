import sys,unicodedata,re
t=open(sys.argv[1],encoding='utf-8').read()
target='Pendiente de aprobación posterior a rechazo'
print('NFC count:', t.count(target))
print('NFD count:', t.count(unicodedata.normalize('NFD',target)))
print('nueva count:', t.count('Pendiente de nueva aprobación posterior a rechazo'))
