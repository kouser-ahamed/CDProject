from OpenGL.GL import *          
from OpenGL.GLU import *          
from OpenGL.GLUT import *        
import math


WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

X0, Y0 = 100, 80
X1, Y1 = 200, 520


def get_zone(dx,dy):
    adx, ady = abs(dx), abs(dy)
    if adx >= ady:
        if dx >= 0 and dy >= 0:
            return 0
        if dx < 0 and dy >= 0:
            return 3
        if dx < 0 and dy < 0:
            return 4
        return 7
    else:         
        if dx >= 0 and dy >= 0:
            return 1
        if dx < 0 and dy >= 0:
            return 2
        if dx < 0 and dy < 0:
            return 5
        return 6


def convert_to_zone_0(x,y,zone):
    if zone == 0:   
        return x, y
    if zone == 1:   
        return y, x
    if zone == 2:   
        return y, -x
    if zone == 3:   
        return -x, y
    if zone == 4:   
        return -x, -y
    if zone == 5:   
        return -y, -x
    if zone == 6:   
        return -y, x
    if zone == 7:   
        return x, -y
    return x, y


def convert_back_from_zone_0(x,y,zone):
    if zone == 0:   
        return x, y
    if zone == 1:   
        return y, x
    if zone == 2:   
        return -y, x
    if zone == 3:   
        return -x, y
    if zone == 4:   
        return -x, -y
    if zone == 5:   
        return -y, -x
    if zone == 6:   
        return y, -x
    if zone == 7:   
        return x, -y
    return x, y

def mid_point_circle(cx, cy, r):
    pts = []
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


def mid_point_line(X1, Y1, X2, Y2):
    points = []  

    dx = X2 - X1
    dy = Y2 - Y1

    zone = get_zone(dx, dy)

    x0_z0, y0_z0 = convert_to_zone_0(X1, Y1, zone)
    x1_z0, y1_z0 = convert_to_zone_0(X2, Y2, zone)

    dx = x1_z0 - x0_z0
    dy = y1_z0 - y0_z0

    dx = abs(dx)
    dy = abs(dy)

    x = x0_z0
    y = y0_z0
    xr,yr= convert_back_from_zone_0(x,y,zone)
    points.append((xr,yr))

    if dx >= dy:
        d = 2 * dy - dx
        for _ in range(dx):
            x += 1
            if d <= 0:
                d += 2 * dy
            else:
                y += 1
                d += 2 * (dy - dx)
            xr,yr= convert_back_from_zone_0(x,y,zone)
            points.append((xr,yr))
    else:
        d = 2 * dx - dy
        for _ in range(dy):
            y += 1
            if d <= 0:
                d += 2 * dx
            else:
                x += 1
                d += 2 * (dx - dy)
            xr,yr= convert_back_from_zone_0(x,y,zone)
            points.append((xr,yr))

    return points


def display():
    glClear(GL_COLOR_BUFFER_BIT)

    glColor3f(1.0, 0.0, 0.0) 
    glPointSize(4.0)

    glBegin(GL_POINTS)
    
    #matha

#     circle_pts = mid_point_circle(500,250,50)
#     for x, y in circle_pts:
#         glVertex2f(float(x), float(y))
    
    
#     circle_pts = mid_point_circle(480,270,5)
#     for x, y in circle_pts:
#         glVertex2f(float(x), float(y))
    
#     circle_pts = mid_point_circle(520,270,5)
#     for x, y in circle_pts:
#         glVertex2f(float(x), float(y))




    points= mid_point_line(420, 250,410,230)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
    circle_pts = mid_point_circle(406,224,5)
    for x, y in circle_pts:
        glVertex2f(float(x), float(y))
    
    
    #body1,2,3
    
     
    points= mid_point_line(200, 250, 450, 250)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
    points= mid_point_line(190,340,420,340)  
    for x, y in points:
        glVertex2f(float(x), float(y))
        
        
    points= mid_point_line(170, 280, 480 ,280)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
        
      #joint  
    points= mid_point_line(200,250,170,280)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
    points= mid_point_line(450,250,480,280)  
    for x, y in points:
        glVertex2f(float(x), float(y))
        
    points= mid_point_line(480,280,420,340)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
        
    # leg
    
    points= mid_point_line(190,340,110,430)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
    points= mid_point_line(170,280,50,430)  
    for x, y in points:
        glVertex2f(float(x), float(y))
        
    points= mid_point_line(110,430,50,430)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
        
    # pakha bottom
    points= mid_point_line(290,250,240,210)
    for x, y in points:
        glVertex2f(float(x), float(y))
    
    points= mid_point_line(340,250,290,210)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
    points= mid_point_line(240,210,290,210)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
    # top pakha
    points= mid_point_line(290,340,240,380)
    for x, y in points:
        glVertex2f(float(x), float(y))
    points= mid_point_line(340,340,290,380)
    for x, y in points:
        glVertex2f(float(x), float(y))
    points= mid_point_line(240,380,290,380)
    for x, y in points:
        glVertex2f(float(x), float(y))
        
        
    #window circle
    circle_pts = mid_point_circle(290,310,8)
    for x, y in circle_pts:
        glVertex2f(float(x), float(y))
        
    circle_pts = mid_point_circle(315,310,8)
    for x, y in circle_pts:
        glVertex2f(float(x), float(y))
        
    circle_pts = mid_point_circle(340,310,8)
    for x, y in circle_pts:
        glVertex2f(float(x), float(y))
        
    circle_pts = mid_point_circle(365,310,8)
    for x, y in circle_pts:
        glVertex2f(float(x), float(y))
        
    circle_pts = mid_point_circle(265,310,8)
    for x, y in circle_pts:
        glVertex2f(float(x), float(y))
        
    circle_pts = mid_point_circle(240,310,8)
    for x, y in circle_pts:
        glVertex2f(float(x), float(y))
    circle_pts = mid_point_circle(215,310,8)
    for x, y in circle_pts:
        glVertex2f(float(x), float(y))
        
#     points= mid_point_line(160,100,160,30)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
    
#     points= mid_point_line(350,100,350,30)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
    
#     points= mid_point_line(370,100,370,30)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
        
        
        
# #     #pet
    
#     points= mid_point_line(100,100, 400,100)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
        
#     points= mid_point_line(100,100,100,300)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
    
#     points= mid_point_line(100,300,400,300)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
    
#     points= mid_point_line(400,100,400,300)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
        
        
        
# #     #ghar
#     points= mid_point_line(400,250,450,250)
#     for x, y in points:
#         glVertex2f(float(x), float(y))

#     points= mid_point_line(400,230,450,230)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
        
# #    #legu  
#     points= mid_point_line(80,250,100,250)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
        
        
#     points= mid_point_line(80,250,80,130)
#     for x, y in points:
#         glVertex2f(float(x), float(y))
        
    
    
#     circle_pts = mid_point_circle(500,230,20)
#     for x, y in circle_pts:
#         if y>230:
#             glVertex2f(float(x), float(y))
    

# #    #matha

    # circle_pts = mid_point_circle(500,250,20)
    # for x, y in circle_pts:
    #     if y < 250:
    #         glVertex2f(float(x), float(y))

    glEnd()

    glutSwapBuffers()


def reshape(width, height):
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, width, 0, height)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def init_glut_window():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(400, 100)
    glutCreateWindow(b"DDA Line Drawing Algorithm - PyOpenGL + GLUT")
    glutDisplayFunc(display)  
    glutReshapeFunc(reshape)  
    glClearColor(0.0, 0.0, 0.0, 1.0) 


def main():
    init_glut_window()
    glutMainLoop()


if __name__ == "__main__":
    main()
