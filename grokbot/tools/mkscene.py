"""mk(id, a, b, svg_inner, bg, extra js, css, html): write a scene file"""
def mk(i,a,b,svg,bg='#fefefe',js='',css='',html='',defs='',pre=''):
    ex=f', (f) => {{\n{js}\n    }}' if js else ''
    open(f'compositions/{i}.html','w').write(f'''<template>
  <style>
    #{i} {{ position: absolute; inset: 0; background: {bg}; overflow: hidden; }}
    #{i} > svg {{ position: absolute; inset: 0; }}{css}
  </style>
  <div id="{i}" data-composition-id="{i}" data-width="1920" data-height="1080">{html}
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" xml:space="preserve">{f"<defs>{defs}</defs>" if defs else ""}
{svg}
    </svg>
  </div>
  <script>
  (() => {{{pre}
    RT.auto("{i}", {a}, {b}{ex});
  }})();
  </script>
</template>
''')
    L=[l.split() for l in open('scenes.txt') if l.strip()];L=[l for l in L if l[0]!=i]+[[i,str(a),str(b)]];L.sort(key=lambda l:int(l[1]))
    open('scenes.txt','w').write('\n'.join(' '.join(l) for l in L)+'\n')
