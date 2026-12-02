"""Arte procedural original, sin archivos externos."""
import pygame as pg
import math

def escenario(s, nombre, tick):
    zona = sum(map(ord,nombre)) % 4
    paletas=[((49,65,54),(62,78,61)),((65,53,45),(79,65,53)),((43,48,65),(55,60,77)),((57,42,51),(72,51,59))]
    a,b=paletas[zona]
    for i in range(44,680,32):
        for j in range(112,500,32):
            pg.draw.rect(s,a if (i//32+j//32)%2 else b,(i,j,30,30))
            pg.draw.line(s,tuple(max(0,c-9) for c in a),(i,j+29),(i+29,j+29))
    for x in range(44,680,32):
        pg.draw.rect(s,(29,31,39),(x,105,30,18))
        pg.draw.rect(s,(88,91,100),(x,105,30,5))
    for y in range(125,500,24):
        for x in (44,660):
            pg.draw.rect(s,(34,36,43),(x,y,22,22))
            pg.draw.line(s,(91,92,100),(x,y),(x+20,y),2)
    for x in range(110,630,64):
        pg.draw.line(s,(38,42,48),(x,390),(x+12,400),2)
        pg.draw.line(s,(38,42,48),(x+12,400),(x+5,410),2)
    for x in (52,660):
        for y in (205,440):
            pg.draw.rect(s,(35,34,40),(x-8,y-25,16,35))
            pg.draw.rect(s,(105,94,77),(x-10,y-25,20,8))
            for r,c in [(22,(95,58,32)),(12,(220,118,42)),(5,(255,220,110))]:
                pg.draw.circle(s,c,(x,y-20+int(math.sin(tick/120)*3)),r)
    for x in (180,500):
        pg.draw.rect(s,(35,40,45),(x,460,45,20))
        pg.draw.rect(s,(98,100,95),(x,454,45,10))

def heroe(s,x,y,tick,moviendo,ataque):
    paso=int(math.sin(tick/80)*4) if moviendo else 0
    pg.draw.ellipse(s,(20,24,28),(x-19,y+13,38,12))
    pg.draw.polygon(s,(37,83,140),[(x-13,y-7),(x+13,y-7),(x+18,y+20),(x-18,y+20)])
    for dx,dy in [(-9,paso),(3,-paso)]:
        pg.draw.rect(s,(54,47,42),(x+dx,y+12+dy,7,11))
    pg.draw.rect(s,(105,121,137),(x-12,y-5,24,20))
    pg.draw.rect(s,(193,202,208),(x-13,y-22,26,20))
    pg.draw.rect(s,(235,238,220),(x-10,y-21,19,4))
    pg.draw.rect(s,(38,44,55),(x-9,y-13,18,5))
    pg.draw.rect(s,(221,180,74),(x-3,y+8,6,5))
    pg.draw.polygon(s,(180,144,68),[(x-20,y-5),(x-9,y-5),(x-9,y+11),(x-15,y+17),(x-20,y+11)])
    pg.draw.line(s,(230,230,220),(x+15,y+8),(x+29,y-19),5)
    if ataque:
        pg.draw.arc(s,(255,224,150),(x-34,y-34,85,75),0.2,2.7,5)

def icono(s,obj,x,y):
    t=obj.casefold()
    if "poc" in t:
        pg.draw.rect(s,(210,220,225),(x+5,y,7,6))
        pg.draw.rect(s,(190,55,90),(x+2,y+6,13,13),border_radius=4)
    elif "llave" in t:
        pg.draw.circle(s,(242,194,65),(x+6,y+6),5,2)
        pg.draw.line(s,(242,194,65),(x+9,y+9),(x+17,y+17),3)
    elif "capa" in t:
        pg.draw.polygon(s,(118,95,185),[(x+5,y),(x+13,y),(x+18,y+19),(x,y+19)])
    elif "manzana" in t:
        pg.draw.circle(s,(190,53,49),(x+9,y+11),7)
        pg.draw.line(s,(80,130,55),(x+9,y+5),(x+14,y),3)
    else:
        pg.draw.line(s,(210,220,225),(x+2,y+17),(x+16,y+2),4)
        pg.draw.line(s,(225,178,75),(x,y+10),(x+9,y+19),3)
