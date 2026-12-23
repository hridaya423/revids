STD=[.555,.275,.143,.07,.03]
def out(n): # incoming name -> {offset: outgoing weight}
    if n in('lake','beet','aqua'): return {-1+i:v for i,v in enumerate([.555,.277,.148,.075,.028])}
    if n=='moz': return dict(zip(range(-2,4),[.636,.307,.166,.084,.037,.012]))
    if n=='neb': return dict(zip(range(-3,3),[.955,.64,.39,.207,.085,.022]))
    if n=='xray': return dict(zip(range(-2,3),[.65,.35,.16,.06,.01]))
    return {-2+i:v for i,v in enumerate(STD)}
