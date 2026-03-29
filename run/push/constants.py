
# ============================================================================
# UI ALIGNMENT CONSTANTS
# ============================================================================
# the values here are copied from Object.Alignments to avoid a circular
# import; they're plain strings used by UI helper code.
CENTER = 'center'
TOP_RIGHT = 'top_right'
TOP_LEFT = 'top_left'
TOP = 'top'
BOTTOM_LEFT = 'bottom_left'
BOTTOM_RIGHT = 'bottom_right'
BOTTOM = 'bottom'
RIGHT = 'right'
LEFT = 'left'
MIDDLE = 'middle'

# ============================================================================
# COLOR CONSTANTS
# ============================================================================
# Primary Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Secondary Colors
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)

# Material Design Colors
INDIGO = (63, 81, 181)
TEAL = (0, 150, 136)
ORANGE = (255, 152, 0)
PURPLE = (156, 39, 176)
PINK = (233, 30, 99)
LIME = (205, 220, 57)
DEEP_ORANGE = (255, 87, 34)

# ============================================================================
# SCREEN CONSTANTS
# ============================================================================
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# ============================================================================
# GAME CONSTANTS
# ============================================================================
FPS = 60
DELTA_TIME_TARGET = 1.0 / FPS

# ============================================================================
# INPUT CONSTANTS (pygame key codes)
# ============================================================================
import pygame
pygame.init()

KEY_UP = pygame.K_UP
KEY_DOWN = pygame.K_DOWN
KEY_LEFT = pygame.K_LEFT
KEY_RIGHT = pygame.K_RIGHT
KEY_SPACE = pygame.K_SPACE
KEY_ENTER = pygame.K_RETURN
KEY_ESCAPE = pygame.K_ESCAPE
KEY_SHIFT = pygame.K_LSHIFT
KEY_CTRL = pygame.K_LCTRL
KEY_ALT = pygame.K_LALT
KEY_W = pygame.K_w
KEY_A = pygame.K_a
KEY_S = pygame.K_s
KEY_D = pygame.K_d

# ============================================================================
# FONT CONSTANTS
# ============================================================================
FONT_SMALL = 12
FONT_MEDIUM = 24
FONT_LARGE = 36
FONT_XLARGE = 48

# ============================================================================
# ANIMATION EASINGS
# ============================================================================
EASING_LINEAR = 'linear'
EASING_EASE_IN = 'ease-in'
EASING_EASE_OUT = 'ease-out'
EASING_EASE_IN_OUT = 'ease-in-out'
EASING_EASE_IN_CUBIC = 'ease-in-cubic'
EASING_EASE_OUT_CUBIC = 'ease-out-cubic'
EASING_EASE_IN_OUT_CUBIC = 'ease-in-out-cubic'
EASING_EASE_IN_SINE = 'ease-in-sine'
EASING_EASE_OUT_SINE = 'ease-out-sine'
EASING_EASE_IN_OUT_SINE = 'ease-in-out-sine'
EASING_BOUNCE = 'bounce'
EASING_BOUNCE_IN = 'bounce-in'
EASING_LIST = [EASING_LINEAR, EASING_BOUNCE, EASING_BOUNCE_IN, EASING_EASE_IN, 
               EASING_EASE_IN_CUBIC, EASING_EASE_IN_OUT, EASING_EASE_IN_OUT_CUBIC, 
               EASING_EASE_IN_OUT_SINE, EASING_EASE_IN_SINE, EASING_EASE_OUT, 
               EASING_EASE_OUT_CUBIC, EASING_EASE_OUT_SINE
]


