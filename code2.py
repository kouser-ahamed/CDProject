from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math

def draw_points(x, y):
    glBegin(GL_POINTS)    pts = []
    x = 0
    y = r
    d = 1 - r

    def plot8(cx, cy, x, y):
        pts.extend([
            (cx + x, cy + y),
            (cx + y, cy + x),
            (cx + y, cy - x),
            (cx + x, cy - y),
            (cx - x, cy - y),
            (cx - y, cy - x),
            (cx - y, cy + x),
            (cx - x, cy + y),
        ])

    plot8(cx, cy, x, y)
    while x <= y:
        x += 1
        if d < 0:
            d += 2 * x + 1
        else:
            y -= 1
            d += 2 * (x - y) + 1
        plot8(cx, cy, x, y)

    return pts


def get_zero(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1

    if abs(dx) >= abs(dy):
        if dx >= 0 and dy >= 0:
            zone = 0
        elif dx >= 0 and dy < 0:
            zone = 7
        elif dx < 0 and dy >= 0:
            zone = 3
        else:
            zone = 4
    else:
        if dx >= 0 and dy >= 0:
            zone = 1
        elif dx >= 0 and dy < 0:
            zone = 6
        elif dx < 0 and dy >= 0:
            zone = 2
        else:
            zone = 5

    return zone

def convert_to_zone0(x, y, zone):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return y, -x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return -y, x
    elif zone == 7:
        return x, -y

def convert_back_from_zone0(x, y, zone):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return -y, x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return y, -x
    elif zone == 7:
        return x, -y

def midPointLine(x1, y1, x2, y2):
    points = []

    zone = get_zero(x1, y1, x2, y2)

    x0zone0, y0zone0 = convert_to_zone0(x1, y1, zone)
    x1zone0, y1zone0 = convert_to_zone0(x2, y2, zone)

    dx = x1zone0 - x0zone0
    dy = y1zone0 - y0zone0
    d = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)

    x = x0zone0
    y = y0zone0

    while x <= x1zone0:
        xr, yr = convert_back_from_zone0(x, y, zone)
        draw_points(xr, yr)

        if d <= 0:
            d += incE
        else:
            d += incNE
            y += 1

        x += 1

             
def iterate():
    glViewport(0, 0, 800, 600)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, 800, 0, 600)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()
    glColor3f(1.0, 0.0, 0.0)
    
    
    midPointLine(200, 250, 450, 250)
    midPointLine(170, 280, 480 ,280)
    midPointLine(190,340,420,340)
    
    midPointLine(200,250,170,280)
    
    midPointLine(450,250,480,280)
    
    midPointLine(480,280,420,340)
    
    #leg
    midPointLine(190,340,110,430)
    midPointLine(170,280,50,430)
    midPointLine(110,430,50,430)
    
    #pakha bottom
    midPointLine(290,250,240,210)
    midPointLine(340,250,290,210)
    midPointLine(240,210,290,210)
    
    
    #top pakha
    midPointLine(290,340,240,380)
    midPointLine(340,340,290,380)
    midPointLine(240,380,290,380)
    
    
    MidpointCircle(290,320,10)
    
    
    
    # midPointLine(200, 250, 450, 250)
    # midPointLine(200, 250, 450, 250)
    # midPointLine(200, 250, 450, 250)
    # midPointLine(200, 250, 450, 250)
    # midPointLine(200, 250, 450, 250)
    # midPointLine(200, 250, 450, 250)

    

    # r = 90
    # cx, cy = 400, 340
    # x = 0
    # y = r
    # d = 1 - r

    # while x < y:
    #     draw_points(cx + x, cy - y)
    #     draw_points(cx + y, cy - x)
    #     draw_points(cx + x, cy + y)
    #     draw_points(cx + y, cy + x) 

    #     x += 1
    #     if d < 0:
    #         d += 2*x + 1
    #     else:
    #         y -= 1
    #         d += 2*(x - y) + 1
    
    # r = 90
    # cx, cy = 400, 160
    # x = 0
    # y = r
    # d = 1 - r

    # while x < y:
    #     draw_points(cx - x, cy - y)
    #     draw_points(cx - y, cy + x)
    #     draw_points(cx - y, cy - x)
    #     draw_points(cx - x, cy + y) 

    #     x += 1
    #     if d < 0:
    #         d += 2*x + 1
    #     else:
    #         y -= 1
    #         d += 2*(x - y) + 1

    glutSwapBuffers()


glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
glutInitWindowSize(800, 600)
glutInitWindowPosition(400, 100)
glutCreateWindow(b"Zone-Based Midpoint Line + Midpoint Circle ")
glutDisplayFunc(showScreen)
glutMainLoop()