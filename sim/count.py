import sys, importlib, collections
mod=importlib.import_module(sys.argv[1] if len(sys.argv)>1 else 'design_v1'); nl=mod.design()
MSI={'C393':('74LS393',2),'JK107':('74LS107',2),'D74':('74LS74',2),'C161':('74LS161',1),'C191':('74LS191',1),
     'DEC154':('74LS154',1),'DEC138':('74LS138',1),'DEC42':('74LS42',1),'SR279':('74LS279',4),'MONO556':('NE556',2),
     'C4026':('CD4026',1),'MUX151':('74HCT151',1)}
units=collections.Counter(); gates=collections.Counter(); diodes=0
for typ,ref,unit,pins,par in nl.insts:
    if typ in MSI: units[(MSI[typ][0],ref)]+=1
    elif typ.startswith(('DAND','DOR')): diodes+=len(pins['I'])
    elif ref in ('X','OSCG') or typ=='SWMUX': pass
    else:
        k=typ
        if typ=='AOI': k='AOI22'
        gates[k]+=1
msi=collections.Counter(); 
for (p,ref),n in units.items(): msi[p]+=1
print('MSI-Bausteine:'); [print(f'  {p:10s} {n}') for p,n in sorted(msi.items())]
print('Gatter-Funktionen:',dict(gates),' Summe',sum(gates.values()))
print('Dioden:',diodes)
