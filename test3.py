from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import random

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Animation state
offset_x = -200       # start a bit left so plane enters runway nicely
offset_y = 0
takeoff_started = False
plane_angle = 0.0     # degrees (used for smooth rotation)
light_on = True
flame_frame = 0

# Clouds: list of (x,y,radius, speed)
clouds = [
    [-200, 520, 30, 0.2],
    [-50, 560, 22, 0.15],
    [100, 530, 28, 0.18],
    [400, 560, 24, 0.12],
    [700, 540, 26, 0.14],
]

# Tree positions (x base, y base)
trees = [
    (20, 90),
    (80, 95),
    (720, 95),
    (660, 90),
    (540, 100),
]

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
    if zone == 0:   return x, y
    if zone == 1:   return y, x
    if zone == 2:   return y, -x
    if zone == 3:   return -x, y
    if zone == 4:   return -x, -y
    if zone == 5:   return -y, -x
    if zone == 6:   return -y, x
    if zone == 7:   return x, -y
    return x, y


def convert_back_from_zone_0(x,y,zone):
    if zone == 0:   return x, y
    if zone == 1:   return y, x
    if zone == 2:   return -y, x
    if zone == 3:   return -x, y
    if zone == 4:   return -x, -y
    if zone == 5:   return -y, -x
    if zone == 6:   return y, -x
    if zone == 7:   return x, -y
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

# ========================================
#           EXTRA DRAW HELPERS
# ========================================
def draw_runway(gl_begin=True):
    """Draw runway - base grey, dotted center line and perspective edges."""
    # main base
    runway_lines = [
        mid_point_line(0, 80, 800, 80),     # bottom
        mid_point_line(0, 160, 800, 160),   # top
    ]
    # edges perspective
    left_edge = mid_point_line(0, 80, 300, 0)
    right_edge = mid_point_line(800, 80, 500, 0)

    # Draw base
    glColor3f(0.35, 0.35, 0.35)
    for line in runway_lines:
        for x, y in line:
            glVertex2f(x, y)

    # Dotted center white line
    glColor3f(1, 1, 1)
    for start in range(0, 800, 80):
        dot = mid_point_line(start, 120, start + 40, 120)
        for x, y in dot:
            glVertex2f(x, y)

    # edge lines
    glColor3f(0.7, 0.7, 0.7)
    for p in left_edge: glVertex2f(*p)
    for p in right_edge: glVertex2f(*p)

def draw_runway_lights():
    """Small blinking lights along runway center/edges."""
    global light_on
    # lights along center (both sides)
    positions = []
    for x in range(20, 780, 60):
        positions.append((x, 100))   # center row
    for x,y in positions:
        if light_on:
            glColor3f(1.0, 1.0, 0.2)  # yellow when on
        else:
            glColor3f(0.2, 0.2, 0.05) # dim when off
        for px,py in mid_point_circle(x, y, 2):
            glVertex2f(px, py)

    # edge lights (green on left, red on right)
    for x in range(40, 780, 80):
        # left edge green
        for px,py in mid_point_circle(x, 83, 2):
            glColor3f(0.0, 0.9, 0.0) if light_on else glColor3f(0.05,0.25,0.05)
            glVertex2f(px, py)
        # right edge red
        for px,py in mid_point_circle(x, 157, 2):
            glColor3f(0.9, 0.0, 0.0) if light_on else glColor3f(0.25,0.05,0.05)
            glVertex2f(px, py)

def draw_trees():
    """Simple stylized trees beside runway."""
    for tx, ty in trees:
        # trunk (rect using small vertical lines)
        glColor3f(0.45, 0.22, 0.05)
        for x,y in mid_point_line(tx+4, ty, tx+6, ty+18):
            glVertex2f(x, y)
        # foliage - three circles making a triangle canopy
        glColor3f(0.06, 0.4, 0.06)
        for px,py in mid_point_circle(tx+5, ty+28, 14):
            glVertex2f(px, py)
        for px,py in mid_point_circle(tx-8, ty+20, 10):
            glVertex2f(px, py)
        for px,py in mid_point_circle(tx+18, ty+20, 10):
            glVertex2f(px, py)

def draw_clouds():
    """Moving white clouds (background)."""
    glColor3f(1.0, 1.0, 1.0)
    for c in clouds:
        cx, cy, r, sp = c
        # draw cloud as 3 overlapping circles
        for px,py in mid_point_circle(cx, cy, int(r*0.9)):
            glVertex2f(px, py)
        for px,py in mid_point_circle(cx + int(r*0.6), cy+4, int(r*0.7)):
            glVertex2f(px, py)
        for px,py in mid_point_circle(cx - int(r*0.6), cy+4, int(r*0.7)):
            glVertex2f(px, py)

def draw_jet_flame_local():
    """Draw flickering jet flame attached to plane tail in plane-local coordinates.
       The flame center (approx) is at plane tail around (50,430) in original coords.
    """
    global flame_frame
    # flame flicker parameters
    flick = (math.sin(flame_frame * 0.5) + 1.0) * 0.5  # 0..1
    # vary radius & length
    r1 = 4 + flick * 3
    r2 = 8 + flick * 4
    tail_x, tail_y = 50, 430
    # inner hot (yellow)
    glColor3f(1.0, 0.9, 0.2)
    for px,py in mid_point_circle(tail_x - 6 - int(flick*6), tail_y, int(r1)):
        glVertex2f(px, py)
    # outer (orange)
    glColor3f(1.0, 0.45, 0.05)
    for px,py in mid_point_circle(tail_x - 14 - int(flick*8), tail_y, int(r2)):
        glVertex2f(px, py)
    # a few sparks
    if flame_frame % 3 == 0:
        glColor3f(1.0, 0.6, 0.1)
        for px,py in mid_point_circle(tail_x - 20 - int(flick*10), tail_y + 3, 2):
            glVertex2f(px, py)

# ========================================
#               DISPLAY
# ========================================
def display():
    global offset_x, offset_y, plane_angle, flame_frame

    glClear(GL_COLOR_BUFFER_BIT)
    glPointSize(3)

    # ---------- Background (sky) ----------
    glBegin(GL_POINTS)
    glColor3f(0.05, 0.15, 0.35)  # deep sky (points form background)
    # fill background with scattered points (cheap sky)
    for y in range(360, WINDOW_HEIGHT, 8):
        for x in range(0, WINDOW_WIDTH, 16):
            glVertex2f(x, y)
    glEnd()

    # ---------- Clouds (behind everything) ----------
    glBegin(GL_POINTS)
    draw_clouds()
    glEnd()

    # ---------- Runway and scenery ----------
    glBegin(GL_POINTS)
    draw_runway()
    draw_runway_lights()
    draw_trees()
    glEnd()

    # ---------- Airplane (transformed for movement & rotation) ----------
    # We'll rotate about approximate plane center (320,300)
    plane_cx, plane_cy = 320.0, 300.0

    # Use a transformation so all original coordinates stay the same
    glPushMatrix()
    # translate by movement
    glTranslatef(offset_x, offset_y, 0.0)
    # translate to pivot, rotate, translate back
    glTranslatef(plane_cx, plane_cy, 0.0)
    glRotatef(plane_angle, 0.0, 0.0, 1.0)
    glTranslatef(-plane_cx, -plane_cy, 0.0)

    glBegin(GL_POINTS)
    # Draw flame first (so it appears behind the plane)
    draw_jet_flame_local()

    # Draw plane (your original drawing calls unchanged)
    glColor3f(1.0, 0.0, 0.0)

    # Nose + small circle
    for x,y in mid_point_line(420, 250, 410, 230):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_circle(406,224,5):
        glVertex2f(float(x), float(y))

    # body1,2,3
    for x,y in mid_point_line(200, 250, 450, 250):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(190,340,420,340):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(170, 280, 480 ,280):
        glVertex2f(float(x), float(y))

    # joint
    for x,y in mid_point_line(200,250,170,280):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(450,250,480,280):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(480,280,420,340):
        glVertex2f(float(x), float(y))

    # leg
    for x,y in mid_point_line(190,340,110,430):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(170,280,50,430):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(110,430,50,430):
        glVertex2f(float(x), float(y))

    # pakha bottom
    for x,y in mid_point_line(290,250,240,210):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(340,250,290,210):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(240,210,290,210):
        glVertex2f(float(x), float(y))

    # top pakha
    for x,y in mid_point_line(290,340,240,380):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(340,340,290,380):
        glVertex2f(float(x), float(y))
    for x,y in mid_point_line(240,380,290,380):
        glVertex2f(float(x), float(y))

    # windows (circles)
    for cx in [240, 265, 290, 315, 340, 365, 215]:
        for x,y in mid_point_circle(cx,310,8):
            glVertex2f(float(x), float(y))

    glEnd()
    glPopMatrix()

    glutSwapBuffers()

# ========================================
#          TIMER FOR ANIMATION
# ========================================
def timer(v):
    global offset_x, offset_y, takeoff_started, plane_angle, light_on, flame_frame

    # Move plane to right
    offset_x += 2.0

    # Move clouds (wrap around)
    for c in clouds:
        c[0] += c[3]
        if c[0] - c[2] > WINDOW_WIDTH + 50:
            c[0] = -100 - random.randint(0, 200)

    # Start takeoff after the plane reaches center-ish
    if offset_x > 400:
        takeoff_started = True

    # When taking off, slowly increase y offset and rotate up smoothly
    if takeoff_started:
        # gentle upward curve + slight increase in forward speed
        offset_y += 0.6
        offset_x += 0.8
        # plane_angle approaches 14 degrees smoothly
        target = 14.0
        plane_angle += (target - plane_angle) * 0.05

    # flame animation
    flame_frame += 1

    # toggle runway lights every ~400 ms (roughly)
    if (flame_frame % 25) == 0:
        light_on = not light_on

    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)   # ~60 FPS

# ========================================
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
    glutCreateWindow(b"Airplane Takeoff Animation - All Features")
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutTimerFunc(0, timer, 0)
    glClearColor(0.0, 0.0, 0.0, 1.0)

def main():
    init_glut_window()
    glutMainLoop()

if __name__ == "__main__":
    main()
