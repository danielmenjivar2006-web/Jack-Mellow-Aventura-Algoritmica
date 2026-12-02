"""Interfaz 2D de Jack Mellow. Arte vectorial dibujado con Pygame."""
import pygame as pg
from motor_final import Partida, buscar, ordenar
import json
from arte import escenario, heroe, icono
import random
from pathlib import Path

def jugar_grafico():
    pg.init()
    pantalla=pg.display.set_mode((1100,720))
    pg.display.set_caption("Jack Mellow | La fortaleza de Dracor")
    reloj=pg.time.Clock()
    fuente=pg.font.SysFont("consolas",17)
    grande=pg.font.SysFont("georgia",30,bold=True)
    p=Partida(42)
    x,y=340,330
    ruta=[]
    dfs=[]
    consulta=""
    buscando=False
    guardado=False
    archivo=Path.home()/".jack_mellow_ranking.json"
    try:
        ranking=json.loads(archivo.read_text())
        if not isinstance(ranking,list): ranking=[]
        ranking=[r for r in ranking if isinstance(r,dict) and isinstance(r.get("puntos"),int)]
    except (OSError,ValueError): ranking=[]
    def texto(s,px,py,color=(230,222,194),f=None):
        pantalla.blit((f or fuente).render(str(s),True,color),(px,py))
    def panel(rect):
        pg.draw.rect(pantalla,(24,31,42),rect,border_radius=8)
        pg.draw.rect(pantalla,(102,91,65),rect,2,border_radius=8)
    def barra(px,py,w,v,maximo,color):
        pg.draw.rect(pantalla,(55,35,40),(px,py,w,12))
        pg.draw.rect(pantalla,color,(px,py,int(w*max(0,v)/maximo),12))
    def caballero(px,py):
        pg.draw.ellipse(pantalla,(15,19,25),(px-17,py+12,34,10))
        pg.draw.rect(pantalla,(40,105,155),(px-12,py-5,24,24))
        pg.draw.rect(pantalla,(170,181,190),(px-13,py-20,26,20))
        pg.draw.rect(pantalla,(45,50,62),(px-9,py-12,18,5))
        pg.draw.rect(pantalla,(220,184,78),(px+13,py-3,5,20))
        pg.draw.rect(pantalla,(210,220,230),(px+13,py-23,5,22))
    academico=False
    inventario_abierto=False
    modo='inicio'
    ataque_hasta=0
    moviendo=False
    botones=[('Nueva aventura', 'aventura'),('Demostración', 'demo'),('Ranking', 'ranking'),('Controles y créditos', 'ayuda'),('Salir', 'salir')]
    activo=True
    while activo:
        if modo != 'juego':
            pantalla.fill((13,20,31))
            escenario(pantalla,"Castillo",pg.time.get_ticks())
            panel((160,70,780,580))
            texto("JACK MELLOW",365,105,(240,196,90),grande)
            texto("AVENTURA ALGORÍTMICA",365,150)
            opciones=botones if modo=='inicio' else [('Volver','inicio')]
            if modo=='ranking':
                for i,r in enumerate(ranking[:10]): texto(f"{i+1}. {r['puntos']} puntos",390,205+i*25)
            if modo=='ayuda':
                for i,linea in enumerate(["Flechas: caminar | E: interactuar","Espacio: turno de combate | H: curar","B: BFS | D: DFS | U: deshacer | F: buscar","P: pausa | ESC: menú","Equipo: Ariela Argueta, Giselle Ramirez,","Daniel Menjivar, Milena Potillo, Valeria Gutierrez"]):
                    texto(linea,205,215+i*32)
            if modo=='pausa':
                opciones=[('Continuar','juego'),('Menú principal','inicio')]
            rects=[(pg.Rect(365,220+i*65 if modo in ('inicio','pausa') else 570,370,48),t,a) for i,(t,a) in enumerate(opciones)]
            for rect,t,a in rects:
                pg.draw.rect(pantalla,(65,92,105) if rect.collidepoint(pg.mouse.get_pos()) else (43,57,73),rect,border_radius=8)
                texto(t,rect.x+18,rect.y+13)
            for e in pg.event.get():
                if e.type==pg.QUIT: activo=False
                if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                    for rect,t,a in rects:
                        if rect.collidepoint(e.pos):
                            if a=='salir': activo=False
                            elif a in ('aventura','demo'):
                                p=Partida(42 if a=='demo' else random.randrange(1000000))
                                x,y=340,330
                                ruta=[]; dfs=[]; consulta=""; guardado=False
                                academico=(a=='demo')
                                inventario_abierto=False
                                modo='juego'
                            else: modo=a
                if e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE: modo='juego' if modo=='pausa' else 'inicio'
            pg.display.flip()
            reloj.tick(60)
            continue
        conectadas=__import__("mazmorra").salas_conectadas(p.jugador["sala"])
        puertas=[(pg.Rect(85+i*145,125,115,50),s) for i,s in enumerate(conectadas)]
        for e in pg.event.get():
            if e.type==pg.QUIT: activo=False
            if e.type==pg.KEYDOWN:
                if buscando:
                    if e.key in (pg.K_RETURN,pg.K_ESCAPE): buscando=False
                    elif e.key==pg.K_BACKSPACE: consulta=consulta[:-1]
                    elif e.unicode.isprintable(): consulta=(consulta+e.unicode)[:24]
                    continue
                if e.key in (pg.K_ESCAPE,pg.K_p): modo='pausa'
                elif e.key==pg.K_F1: academico=not academico
                elif e.key==pg.K_i: inventario_abierto=not inventario_abierto
                elif e.key==pg.K_f: buscando=True; consulta=""; inventario_abierto=True
                elif e.key==pg.K_u and not p.resultado: p.deshacer(); x,y=340,330; ruta=[]
                elif e.key==pg.K_h: p.curar()
                elif e.key==pg.K_SPACE: p.atacar(); ataque_hasta=pg.time.get_ticks()+250
                elif e.key==pg.K_e:
                    puerta=next((s for r,s in puertas if r.inflate(45,65).collidepoint(x,y)),None)
                    if puerta:
                        antes=p.jugador["sala"]
                        p.mover(puerta["nombre"])
                        if antes is not p.jugador["sala"]: x,y=340,330; ruta=ruta[1:] if len(ruta)>1 and ruta[1]==puerta['nombre'] else []
                    elif abs(x-340)<65 and abs(y-330)<65: p.recoger()
                    else: p.mensaje="Acércate a una puerta o al cofre."
                elif e.key==pg.K_b:
                    objetivo=next((n for n,s in p.salas.items() if s["objeto"]==("Capa Invisible" if not p.estado.get("tiene_capa") else "Llave dorada")),None)
                    if p.estado.get("tiene_capa") and p.estado.get("tiene_llave"):
                        objetivo=next(n for n,s in p.salas.items() if s["jefe"])
                    ruta=p.grafo.bfs(p.jugador["sala"]["nombre"],objetivo) if objetivo else []
                    p.mensaje="BFS: "+(" > ".join(ruta) if ruta else "Sin ruta")
                elif e.key==pg.K_d: dfs=p.grafo.dfs(p.jugador["sala"]["nombre"]); p.mensaje="DFS: "+str(len(dfs))+" salas alcanzables"
                elif e.key==pg.K_r and p.resultado: p=Partida(42); guardado=False; ruta=[]; dfs=[]; x,y=340,330
        conectadas=__import__('mazmorra').salas_conectadas(p.jugador['sala'])
        puertas=[(pg.Rect(85+i*145,125,115,50),s) for i,s in enumerate(conectadas)]
        teclas=pg.key.get_pressed()
        moviendo=any(teclas[k] for k in (pg.K_UP,pg.K_DOWN,pg.K_LEFT,pg.K_RIGHT,pg.K_w,pg.K_a,pg.K_s))
        if not p.enemigo and not p.resultado and not buscando:
            nx=max(70,min(650,x+4*(teclas[pg.K_RIGHT]-teclas[pg.K_LEFT])))
            ny=max(135,min(480,y+4*(teclas[pg.K_DOWN]-teclas[pg.K_UP])))
            obstaculos=[pg.Rect(180,454,45,26),pg.Rect(500,454,45,26)]
            if not any(r.colliderect(pg.Rect(nx-10,y-8,20,20)) for r in obstaculos): x=nx
            if not any(r.colliderect(pg.Rect(x-10,ny-8,20,20)) for r in obstaculos): y=ny
        pantalla.fill((12,17,25))
        texto("JACK MELLOW",30,18,(230,190,90),grande)
        texto(p.jugador["sala"]["nombre"],32,62)
        panel((30,100,665,410))
        pantalla.set_clip(pg.Rect(32,102,661,406))
        escenario(pantalla,p.jugador['sala']['nombre'],pg.time.get_ticks())
        pantalla.set_clip(None)
        for r,s in puertas:
            color=(205,170,65) if len(ruta)>1 and ruta[1]==s["nombre"] else (93,72,53)
            pg.draw.rect(pantalla,(39,34,32),r.inflate(10,10),border_radius=10)
            pg.draw.rect(pantalla,color,r,border_radius=7)
            for dx in range(12,r.width,18): pg.draw.line(pantalla,(45,35,30),(r.x+dx,r.y+4),(r.x+dx,r.bottom-4),2)
            pg.draw.circle(pantalla,(235,190,80),(r.right-13,r.centery),4)
            texto(s["nombre"][:15],r.x,r.bottom+5)
            if r.inflate(45,65).collidepoint(x,y): texto("E: entrar",r.x,r.y-20)
        if p.jugador["sala"]["objeto"]:
            pg.draw.rect(pantalla,(155,91,37),(318,310,44,32),border_radius=4)
            pg.draw.rect(pantalla,(235,185,64),(337,320,8,10))
            texto(p.jugador["sala"]["objeto"],265,352)
        heroe(pantalla,x,y,pg.time.get_ticks(),moviendo,pg.time.get_ticks()<ataque_hasta)
        if p.enemigo:
            panel((110,205,500,190))
            texto(p.enemigo["nombre"],135,220,(240,120,100),grande)
            pg.draw.polygon(pantalla,(160,50,65),[(430,270),(390,245),(410,310),(470,310),(490,245),(450,270)])
            pg.draw.circle(pantalla,(210,85,80),(440,290),30)
            barra(135,270,220,p.enemigo["vida"],p.enemigo["maximo"],(210,65,65))
            texto("Turnos: "+" > ".join(p.turnos),135,325)
            texto("ESPACIO: siguiente turno",135,350)
        panel((710,20,375,680))
        texto("VIDA  "+str(p.jugador["vida"])+"/100",730,36)
        barra(730,62,330,p.jugador["vida"],100,(65,190,100))
        texto("Puntos: "+str(p.puntos)+" | Pila: "+str(len(p.historial)),730,88)
        texto("INVENTARIO [F buscar]",730,120,(230,190,90))
        texto("Filtro: "+consulta,730,143)
        for i,obj in enumerate(buscar(p.jugador["inventario"],consulta)[:7]):
            icono(pantalla,obj,730,166+i*20)
            texto(obj,755,166+i*20)
        texto("MISIONES",730,315,(230,190,90))
        for i,(k,t,c,d) in enumerate(p.misiones.por_niveles()):
            texto(("[OK] " if c else "[>] " if d else "[X] ")+t[:29],730,340+i*22,(120,220,145) if c else (220,210,180))
        texto("COLA DE EVENTOS: "+str(len(p.eventos)),730,465)
        if p.eventos: texto(p.eventos[0]["descripcion"][:34],730,488)
        texto("MAPA / BFS / DFS",730,520,(230,190,90))
        niveles={}
        for n,s in p.salas.items(): niveles.setdefault(s["nivel"],[]).append(n)
        pos={}
        for nivel,nombres in niveles.items():
            for i,n in enumerate(nombres): pos[n]=(735+int((i+.5)*320/len(nombres)),550+nivel*55)
        for n,s in p.salas.items():
            if s["padre"]: pg.draw.line(pantalla,(95,105,115),pos[n],pos[s["padre"]["nombre"]],2)
        for a,b in zip(ruta,ruta[1:]): pg.draw.line(pantalla,(240,190,65),pos[a],pos[b],4)
        for n,pt in pos.items():
            pg.draw.circle(pantalla,(80,210,130) if n==p.jugador["sala"]["nombre"] else (210,170,70) if n in ruta else (110,150,190) if n in dfs else (110,110,115),pt,8)
        panel((30,525,665,175))
        mensaje=p.mensaje
        for i in range(0,min(len(mensaje),180),65): texto(mensaje[i:i+65],45,540+i//65*22)
        texto("Flechas: caminar | E: interactuar | H: curar",45,615)
        texto("B: ruta | D: explorar | U: deshacer | F1: panel",45,645)
        if p.resultado:
            if not guardado:
                ranking=ordenar(ranking+[{"puntos":p.puntos,"resultado":p.resultado}])[:10]
                try: archivo.write_text(json.dumps(ranking))
                except OSError: pass
                guardado=True
            panel((110,180,500,280))
            texto("VICTORIA" if p.resultado=="victoria" else "DERROTA",140,200,(230,190,90),grande)
            texto("Ranking - mejores puntuaciones",140,250)
            for i,r in enumerate(ranking[:5]): texto(str(i+1)+". "+str(r["puntos"])+" puntos",140,280+i*22)
            texto("R: nueva partida | ESC: salir",140,420)
        if not academico and not p.resultado:
            original=pantalla.copy()
            pantalla.fill((12,17,25))
            vista=pg.transform.smoothscale(original.subsurface((30,100,665,410)),(1064,580))
            pantalla.blit(vista,(18,75))
            texto(p.jugador["sala"]["nombre"],25,12,(230,190,90),grande)
            barra(800,24,260,p.jugador["vida"],100,(65,190,100))
            texto("VIDA "+str(p.jugador["vida"]),800,40)
            texto(p.mensaje[:100],25,665)
            texto("E interactuar | ESP combate | H curar | I inventario | F1 datos | P pausa",25,690)
            if inventario_abierto:
                panel((690,85,390,350))
                texto("INVENTARIO | I cerrar | F buscar",705,100)
                texto("Filtro: "+consulta,705,130)
                for i,obj in enumerate(buscar(p.jugador["inventario"],consulta)[:12]):
                    icono(pantalla,obj,710,160+i*21)
                    texto(obj,735,160+i*21)
        pg.display.flip()
        reloj.tick(60)
    pg.quit()
