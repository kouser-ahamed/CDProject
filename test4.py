from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import random

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Animation state
offset_x = -200
offset_y = 0
takeoff_started = False
plane_angle = 0.0
light_on = True
flame_frame = 0

# Clouds: list of (x,y,radius,speed)
clouds = [
    [-200, 520, 30, 0.2],
    [-50, 560, 22, 0.15],
    [100, 530, 28, 0.18],
    [400, 560, 24, 0.12],
    [700, 540, 26, 0.14],
]

# ==========================
# YOUR ORIGINAL FUNCTIONS
# ==========================
def get_zone(dx,dy):
    adx, ady = abs(dx), abs(dy)
    if adx >= ady:
        if dx>=0 and dy>=0: return 0
        if dx<0 and dy>=0: return 3
        if dx<0 and dy<0: return 4
        return 7
    else:
        if dx>=0 and dy>=0: return 1
        if dx<0 and dy>=0: return 2
        if dx<0 and dy<0: return 5
        return 6

def convert_to_zone_0(x,y,zone):
    if zone==0: return x,y
    if zone==1: return y,x
    if zone==2: return y,-x
    if zone==3: return -x,y
    if zone==4: return -x,-y
    if zone==5: return -y,-x
    if zone==6: return -y,x
    if zone==7: return x,-y
    return x,y

def convert_back_from_zone_0(x,y,zone):
    if zone==0: return x,y
    if zone==1: return y,x
    if zone==2: return -y,x
    if zone==3: return -x,y
    if zone==4: return -x,-y
    if zone==5: return -y,-x
    if zone==6: return y,-x
    if zone==7: return x,-y
    return x,y

def mid_point_circle(cx,cy,r):
    pts=[]
    x=0
    y=r
    d=1-r

    def plot8(cx,cy,x,y):
        pts.extend([
            (cx+x,cy+y),(cx+y,cy+x),
            (cx+y,cy-x),(cx+x,cy-y),
            (cx-x,cy-y),(cx-y,cy-x),
            (cx-y,cy+x),(cx-x,cy+y)
        ])

    plot8(cx,cy,x,y)
    while x<=y:
        x+=1
        if d<0:
            d+=2*x+1
        else:
            y-=1
            d+=2*(x-y)+1
        plot8(cx,cy,x,y)

    return pts

def mid_point_line(X1,Y1,X2,Y2):
    points=[]
    dx=X2-X1
    dy=Y2-Y1
    zone=get_zone(dx,dy)
    x0,y0=convert_to_zone_0(X1,Y1,zone)
    x1,y1=convert_to_zone_0(X2,Y2,zone)
    dx=abs(x1-x0)
    dy=abs(y1-y0)

    x=x0
    y=y0
    points.append(convert_back_from_zone_0(x,y,zone))

    if dx>=dy:
        d=2*dy-dx
        for _ in range(dx):
            x+=1
            if d<=0:
                d+=2*dy
            else:
                y+=1
                d+=2*(dy-dx)
            points.append(convert_back_from_zone_0(x,y,zone))
    else:
        d=2*dx-dy
        for _ in range(dy):
            y+=1
            if d<=0:
                d+=2*dx
            else:
                x+=1
                d+=2*(dx-dy)
            points.append(convert_back_from_zone_0(x,y,zone))

    return points

# ==========================
# DRAW HELPERS
# ==========================
def draw_runway():
    glColor3f(0.35,0.35,0.35)
    for line in [mid_point_line(0,80,800,80), mid_point_line(0,160,800,160)]:
        for x,y in line: glVertex2f(x,y)

    glColor3f(1,1,1)
    for s in range(0,800,80):
        for x,y in mid_point_line(s,120,s+40,120):
            glVertex2f(x,y)

    glColor3f(0.7,0.7,0.7)
    for x,y in mid_point_line(0,80,300,0): glVertex2f(x,y)
    for x,y in mid_point_line(800,80,500,0): glVertex2f(x,y)

def draw_runway_lights():
    global light_on
    # center lights
    for x in range(20,780,60):
        col = (1,1,0.2) if light_on else (0.2,0.2,0.05)
        glColor3f(*col)
        for px,py in mid_point_circle(x,100,2): glVertex2f(px,py)

    # left edge green, right edge red
    for x in range(40,780,80):
        for px,py in mid_point_circle(x,83,2):
            glColor3f(0,0.9,0) if light_on else glColor3f(0.05,0.25,0.05)
            glVertex2f(px,py)
        for px,py in mid_point_circle(x,157,2):
            glColor3f(0.9,0,0) if light_on else glColor3f(0.25,0.05,0.05)
            glVertex2f(px,py)

def draw_clouds():
    glColor3f(1,1,1)
    for c in clouds:
        cx,cy,r,sp=c
        for px,py in mid_point_circle(cx,cy,int(r*0.9)): glVertex2f(px,py)
        for px,py in mid_point_circle(cx+int(r*0.6),cy+4,int(r*0.7)): glVertex2f(px,py)
        for px,py in mid_point_circle(cx-int(r*0.6),cy+4,int(r*0.7)): glVertex2f(px,py)

def draw_jet_flame_local():
    global flame_frame
    flick=(math.sin(flame_frame*0.5)+1)*0.5
    r1=4+flick*3
    r2=8+flick*4
    tx,ty=50,430  

    glColor3f(1,0.9,0.2)
    for px,py in mid_point_circle(tx-6-int(flick*6),ty,int(r1)):
        glVertex2f(px,py)

    glColor3f(1,0.45,0.05)
    for px,py in mid_point_circle(tx-14-int(flick*8),ty,int(r2)):
        glVertex2f(px,py)

# ==========================
# DRAW + ANIMATION
# ==========================
def display():
    global offset_x,offset_y,plane_angle

    glClear(GL_COLOR_BUFFER_BIT)
    glPointSize(3)

    # sky
    glBegin(GL_POINTS)
    glColor3f(0.05,0.15,0.35)
    for y in range(360,600,8):
        for x in range(0,800,16):
            glVertex2f(x,y)
    glEnd()

    glBegin(GL_POINTS)
    draw_clouds()
    draw_runway()
    draw_runway_lights()
    glEnd()

    # airplane with rotation
    plane_cx,plane_cy=320,300
    glPushMatrix()
    glTranslatef(offset_x,offset_y,0)
    glTranslatef(plane_cx,plane_cy,0)
    glRotatef(plane_angle,0,0,1)
    glTranslatef(-plane_cx,-plane_cy,0)

    glBegin(GL_POINTS)
    draw_jet_flame_local()

    glColor3f(1,0,0)
    for x,y in mid_point_line(420,250,410,230): glVertex2f(x,y)
    for x,y in mid_point_circle(406,224,5): glVertex2f(x,y)

    for x,y in mid_point_line(200,250,450,250): glVertex2f(x,y)
    for x,y in mid_point_line(190,340,420,340): glVertex2f(x,y)
    for x,y in mid_point_line(170,280,480,280): glVertex2f(x,y)

    for x,y in mid_point_line(200,250,170,280): glVertex2f(x,y)
    for x,y in mid_point_line(450,250,480,280): glVertex2f(x,y)
    for x,y in mid_point_line(480,280,420,340): glVertex2f(x,y)

    for x,y in mid_point_line(190,340,110,430): glVertex2f(x,y)
    for x,y in mid_point_line(170,280,50,430): glVertex2f(x,y)
    for x,y in mid_point_line(110,430,50,430): glVertex2f(x,y)

    for x,y in mid_point_line(290,250,240,210): glVertex2f(x,y)
    for x,y in mid_point_line(340,250,290,210): glVertex2f(x,y)
    for x,y in mid_point_line(240,210,290,210): glVertex2f(x,y)

    for x,y in mid_point_line(290,340,240,380): glVertex2f(x,y)
    for x,y in mid_point_line(340,340,290,380): glVertex2f(x,y)
    for x,y in mid_point_line(240,380,290,380): glVertex2f(x,y)

    for cx in [240,265,290,315,340,365,215]:
        for x,y in mid_point_circle(cx,310,8):
            glVertex2f(x,y)

    glEnd()
    glPopMatrix()

    glutSwapBuffers()

def timer(_):
    global offset_x,offset_y,takeoff_started,plane_angle,light_on,flame_frame

    offset_x+=2
    for c in clouds:
        c[0]+=c[3]
        if c[0]-c[2] > 900:
            c[0]=-200-random.randint(50,150)

    if offset_x>400:
        takeoff_started=True

    if takeoff_started:
        offset_y+=0.6
        offset_x+=0.8
        plane_angle += (14 - plane_angle)*0.05

    flame_frame+=1
    if flame_frame%25==0:
        light_on=not light_on

    glutPostRedisplay()
    glutTimerFunc(16,timer,0)

def reshape(w,h):
    glViewport(0,0,w,h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0,w,0,h)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE|GLUT_RGBA)
    glutInitWindowSize(WINDOW_WIDTH,WINDOW_HEIGHT)
    glutCreateWindow(b"Airplane Takeoff - No Trees")
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutTimerFunc(0,timer,0)
    glClearColor(0,0,0,1)
    glutMainLoop()

if __name__ == "__main__":
    main()
