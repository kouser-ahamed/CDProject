from OpenGL.GL import *          
from OpenGL.GLU import *          
from OpenGL.GLUT import *        
import math


WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Animation offsets
offset_x = 0
offset_y = 0
takeoff_started = False


# ---------------------------
#  YOUR ORIGINAL FUNCTIONS
# ---------------------------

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
    if zone == 0: return x,y
    if zone == 1: return y,x
    if zone == 2: return y,-x
    if zone == 3: return -x,y
    if zone == 4: return -x,-y
    if zone == 5: return -y,-x
    if zone == 6: return -y,x
    if zone == 7: return x,-y
    return x,y


def convert_back_from_zone_0(x,y,zone):
    if zone == 0: return x,y
    if zone == 1: return y,x
    if zone == 2: return -y,x
    if zone == 3: return -x,y
    if zone == 4: return -x,-y
    if zone == 5: return -y,-x
    if zone == 6: return y,-x
    if zone == 7: return x,-y
    return x,y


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

    x0, y0 = convert_to_zone_0(X1, Y1, zone)
    x1, y1 = convert_to_zone_0(X2, Y2, zone)

    dx = abs(x1 - x0)
    dy = abs(y1 - y0)

    x = x0
    y = y0
    points.append(convert_back_from_zone_0(x, y, zone))

    if dx >= dy:
        d = 2*dy - dx
        for _ in range(dx):
            x += 1
            if d <= 0:
                d += 2*dy
            else:
                y += 1
                d += 2*(dy - dx)
            points.append(convert_back_from_zone_0(x, y, zone))
    else:
        d = 2*dx - dy
        for _ in range(dy):
            y += 1
            if d <= 0:
                d += 2*dx
            else:
                x += 1
                d += 2*(dx - dy)
            points.append(convert_back_from_zone_0(x, y, zone))

    return points


# ========================================
#               DISPLAY
# ========================================
def display():
    global offset_x, offset_y

    glClear(GL_COLOR_BUFFER_BIT)
    glColor3f(1.0, 0.0, 0.0)
    glPointSize(4)
    glBegin(GL_POINTS)

    # A helper to apply movement to all points
    def draw_points(points):
        for x, y in points:
            glVertex2f(x + offset_x, y + offset_y)

    # Nose
    draw_points(mid_point_line(420, 250, 410, 230))
    draw_points(mid_point_circle(406, 224, 5))

    # Body
    draw_points(mid_point_line(200,250,450,250))
    draw_points(mid_point_line(190,340,420,340))
    draw_points(mid_point_line(170,280,480,280))

    # Joints
    draw_points(mid_point_line(200,250,170,280))
    draw_points(mid_point_line(450,250,480,280))
    draw_points(mid_point_line(480,280,420,340))

    # Legs
    draw_points(mid_point_line(190,340,110,430))
    draw_points(mid_point_line(170,280,50,430))
    draw_points(mid_point_line(110,430,50,430))

    # Lower Wing
    draw_points(mid_point_line(290,250,240,210))
    draw_points(mid_point_line(340,250,290,210))
    draw_points(mid_point_line(240,210,290,210))

    # Upper Wing
    draw_points(mid_point_line(290,340,240,380))
    draw_points(mid_point_line(340,340,290,380))
    draw_points(mid_point_line(240,380,290,380))

    # Windows
    for cx in [240, 265, 290, 315, 340, 365, 215]:
        draw_points(mid_point_circle(cx,310,8))

    glEnd()
    glutSwapBuffers()


# ========================================
#          TIMER FOR ANIMATION
# ========================================
def timer(v):
    global offset_x, offset_y, takeoff_started

    offset_x += 2   # move right

    # Start takeoff after 700 px movement
    if offset_x > 700:
        takeoff_started = True

    if takeoff_started:
        offset_y += 1  # go up

    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)   # ~60 FPS


# ========================================
def reshape(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, w, 0, h)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def init_glut_window():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(400, 100)
    glutCreateWindow(b"Airplane Takeoff Animation")
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutTimerFunc(0, timer, 0)
    glClearColor(0, 0, 0, 1)


def main():
    init_glut_window()
    glutMainLoop()


if __name__ == "__main__":
    main()
