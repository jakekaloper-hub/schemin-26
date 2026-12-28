from pathlib import Path as P
import re,xml.etree.ElementTree as E
E.register_namespace('','http://www.w3.org/2000/svg')
def find(file,layer):
 root=E.parse('boards/'+file+'.svg')
 obj=next(q for q in root.iter() if q.get('data-layer')==layer)
 obj.attrib.pop('transform')
 for el in obj.iter():
  for k in ['fill','stroke']:
   if el.get(k,'none')!='none':el.set(k,'#182734')
 return E.tostring(obj,encoding='unicode')
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1030" viewBox="0 0 1440 1030"><rect width="1440" height="1030" fill="#eeeada"/>']
for i,k in enumerate('BDSP'):
 s.append(f'<g transform="translate({156+355*i} 330)">{find("R2-P001",k+"-guard")}</g>')
for i,k in enumerate('JMCELZWK'):
 s.append(f'<g transform="translate({191+350*(i%4)} {633+300*(i//4)})">{find("LB-A",k)}</g>')
s.append('</svg>')
P('isolation.svg').write_text(''.join(s))

