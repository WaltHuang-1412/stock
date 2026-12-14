exec(open('data/2026-12-14/_work/_load.py',encoding='utf-8').read())
rv=m('reversal_alerts')
print(' '.join(f"{c}{chip[c]['n']}{'*' if c in tm else ''}:L{rv.get(c,{}).get('level','?')}" for c in pool if c in chip))
