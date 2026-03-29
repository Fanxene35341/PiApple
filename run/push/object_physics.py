from typing import Dict, List, Optional, Union, Tuple
import pygame, math, random
from object_UI import Frame
from constants import *


pygame.init()


class Material:
    """Physical material descriptor.

    Attributes:
        name: human-readable name
        density: kg/m³ (used for mass/volume and buoyancy)
        color: RGB used for drawing when material-driven
        static_friction: coefficient of static friction [0..1]
        kinetic_friction: coefficient of kinetic friction [0..1]
        elasticity: restitution coefficient [0..1]
    """
    def __init__(self,
                 name: str,
                 density: float,
                 color: Tuple[int, int, int],
                 static_friction: float = 0.6,
                 kinetic_friction: float = 0.4,
                 elasticity: float = 0.2):
        self.name = name
        self.density = density
        self.color = color
        self.static_friction = static_friction
        self.kinetic_friction = kinetic_friction
        self.elasticity = elasticity


# common materials for convenience
MATERIALS: Dict[str, Material] = {
    'wood': Material('Wood', 700, (160, 110, 60), static_friction=0.5, kinetic_friction=0.3, elasticity=0.3),
    'iron': Material('Iron', 7874, (150, 150, 150), static_friction=0.6, kinetic_friction=0.4, elasticity=0.1),
    'water': Material('Water', 1000, (0, 150, 255), static_friction=0.0, kinetic_friction=0.0, elasticity=0.0),
    'rubber': Material('Rubber', 1522, (50, 50, 50), static_friction=0.9, kinetic_friction=0.7, elasticity=0.8),
    'special': Material('Special', 7874, (150, 150, 150), static_friction=0.6, kinetic_friction=0.5, elasticity=1.0)
}

class Ground:
    """Ground/floor definition with material and direction.

    Attributes:
        material: Material of the ground surface
        direction: Direction of ground normal ('down', 'up', 'left', 'right')
        y: Y position of ground (for horizontal grounds)
        color: Display color (defaults to material color)
    """
    def __init__(self, material: Material, direction: str = 'down', y: float = 0,*, color: Optional[Tuple[int, int, int]] = None):
        self.material = material
        self.direction = direction.lower()
        self.y = y
        self.color = material.color if color is None else color
        if self.direction not in ['up', 'down', 'left', 'right']:
            raise ValueError(f"Invalid ground direction: {direction}")

    def draw(self, surface: pygame.Surface, camera: 'Camera' = None):
        """Draw the ground based on direction with camera offset and zoom, extending far beyond viewport."""
        width = surface.get_width()
        height = surface.get_height()
        
        # Apply camera offset and zoom
        cam_x = camera.x if camera else 0
        cam_y = camera.y if camera else 0
        zoom = camera.zoom if camera else 1.0
        
        # Screen center for zoom transformation
        screen_center_x = width / 2
        screen_center_y = height / 2
        
        # Extend ground line far beyond visible area (large buffer for scrolling)
        buffer = 2000
        
        if self.direction in ['down', 'up']:
            start_x = screen_center_x + (-buffer - cam_x) * zoom
            end_x = screen_center_x + (width + buffer - cam_x) * zoom
            y = screen_center_y + (self.y - cam_y) * zoom
            pygame.draw.line(surface, self.color, (int(start_x), int(y)), (int(end_x), int(y)), 3)
        elif self.direction in ['left', 'right']:
            x = screen_center_x + (self.y - cam_x) * zoom
            start_y = screen_center_y + (-buffer - cam_y) * zoom
            end_y = screen_center_y + (height + buffer - cam_y) * zoom
            pygame.draw.line(surface, self.color, (int(x), int(start_y)), (int(x), int(end_y)), 3)


class Camera:
    """Controls viewport and perspective for rendering.

    Attributes:
        x, y: Camera position in world space
        view_direction: Current view perspective ('top', 'side', 'back')
        zoom: Zoom level (1.0 = normal, < 1.0 = zoomed out, > 1.0 = zoomed in)
        pan_min_x, pan_max_x: Horizontal pan limits
        pan_min_y, pan_max_y: Vertical pan limits
        zoom_min, zoom_max: Zoom level limits
    """
    def __init__(self, x: float = 0, y: float = 0, view_direction: str = 'top',
                 zoom: float = 1.0, pan_min_x: float = -1000, pan_max_x: float = 1000,
                 pan_min_y: float = -1000, pan_max_y: float = 1000,
                 zoom_min: float = 0.5, zoom_max: float = 3.0):
        self.x = x
        self.y = y
        self.view_direction = view_direction.lower()
        self.zoom = zoom
        self.pan_min_x = pan_min_x
        self.pan_max_x = pan_max_x
        self.pan_min_y = pan_min_y
        self.pan_max_y = pan_max_y
        self.zoom_min = zoom_min
        self.zoom_max = zoom_max
        
        if self.view_direction not in ['top', 'side', 'back']:
            raise ValueError(f"Invalid view direction: {view_direction}")

    def handle_input(self, keys):
        """Move camera with arrow keys, respecting pan limits."""
        speed = 5
        if keys[pygame.K_LEFT]:
            self.x = max(self.pan_min_x, self.x - speed)
        if keys[pygame.K_RIGHT]:
            self.x = min(self.pan_max_x, self.x + speed)
        if keys[pygame.K_UP]:
            self.y = max(self.pan_min_y, self.y - speed)
        if keys[pygame.K_DOWN]:
            self.y = min(self.pan_max_y, self.y + speed)

    def handle_zoom(self, delta: float):
        """Adjust zoom level with limits. delta > 0 = zoom in, delta < 0 = zoom out."""
        self.zoom = max(self.zoom_min, min(self.zoom_max, self.zoom + delta))

    def toggle_view(self):
        """Cycle through view directions."""
        views = ['top', 'side', 'back']
        current_idx = views.index(self.view_direction)
        self.view_direction = views[(current_idx + 1) % len(views)]

    def draw_bounds(self, surface: pygame.Surface, color: Tuple[int, int, int] = (255, 0, 0)):
        """Draw the camera pan limit boundaries on screen."""
        width = surface.get_width()
        height = surface.get_height()
        
        # Screen center for zoom transformation
        screen_center_x = width / 2
        screen_center_y = height / 2
        
        # Transform world boundaries to screen coordinates
        min_screen_x = screen_center_x + (self.pan_min_x - self.x) * self.zoom
        max_screen_x = screen_center_x + (self.pan_max_x - self.x) * self.zoom
        min_screen_y = screen_center_y + (self.pan_min_y - self.y) * self.zoom
        max_screen_y = screen_center_y + (self.pan_max_y - self.y) * self.zoom
        
        # Draw border rectangle
        border_rect = pygame.Rect(int(min_screen_x), int(min_screen_y), 
                                 int(max_screen_x - min_screen_x), 
                                 int(max_screen_y - min_screen_y))
        pygame.draw.rect(surface, color, border_rect, 2)  # 2 pixel border width


class Wall:
    """Vertical wall definition with material and direction.

    Attributes:
        material: Material of the wall surface
        direction: Direction of wall normal ('left', 'right')
        x: X position of wall (horizontal position)
        color: Display color (defaults to material color)
    """
    def __init__(self, material: Material, direction: str = 'left', x: float = 0):
        self.material = material
        self.direction = direction.lower()
        self.x = x
        self.color = material.color
        if self.direction not in ['left', 'right']:
            raise ValueError(f"Invalid wall direction: {direction}")

    def draw(self, surface: pygame.Surface, camera: 'Camera' = None):
        """Draw the wall based on direction with camera offset and zoom, extending far vertically."""
        width = surface.get_width()
        height = surface.get_height()
        
        # Apply camera offset and zoom
        cam_x = camera.x if camera else 0
        cam_y = camera.y if camera else 0
        zoom = camera.zoom if camera else 1.0
        
        # Screen center for zoom transformation
        screen_center_x = width / 2
        screen_center_y = height / 2
        
        # Extend wall line far beyond visible area (large buffer for scrolling)
        buffer = 2000
        
        x = screen_center_x + (self.x - cam_x) * zoom
        start_y = screen_center_y + (-buffer - cam_y) * zoom
        end_y = screen_center_y + (height + buffer - cam_y) * zoom
        pygame.draw.line(surface, self.color, (int(x), int(start_y)), (int(x), int(end_y)), 3)



class Object:
    def __init__(self, surface: Union[pygame.surface.Surface, Frame], x: int, y: int,
                 mass: Optional[float], shape: str, material: Optional[Material] = None,*, vx: float = 0.,
                 vy: float = 0., radius: Optional[float] = 10., width: Optional[float] = None, height: Optional[float] = None,
                 color: Tuple[int, int, int] = (255, 255, 255), ax: float = 0., ay: float = 0., 
                 gravity: Optional[float] = 9.8, gravity_direction: Optional[str] = 'down',
                 ground: Optional[Ground] = None, size: Optional[Tuple[float, float, float]] = (1, 1, 1),
                 camera: Optional[Camera] = None):
        
        # MEASUREMENTS: mass(kg), velocity(m/s), size(cubic meter), radius(meter)

        self.surface = surface
        self.x = x
        self.y = y
        self.shape = shape.lower()
        self.vx = vx
        self.vy = vy
        self.ax = ax
        self.ay = ay
        self.size = size
        self.camera = camera
        self.ground = ground if ground is not None else Ground(MATERIALS['wood'], 'down', y=500)
        self.gravity_direction = gravity_direction
        self.gravity = gravity
        self.is_grounded = False

        # material overrides color and can influence mass if none supplied
        self.material = material
        if material is not None:
            # compute a simple mass from density * area (2D approximation)
            if mass is None:
                if self.shape == "circle":
                    self.mass = material.density * math.pi * (radius or 10) ** 2
                else:
                    w = width or 20
                    h = height or 20
                    self.mass = material.density * (w * h)
            else:
                self.mass = mass
            self.color = material.color
        else:
            self.mass = mass if mass is not None else 1.0
            self.color = color

        if self.shape == "circle":
            self.radius = radius or 10
        elif self.shape == "rect":
            self.width = width or 20
            self.height = height or 20
        else:
            raise ValueError(f"Unsupported shape: {shape}")
    
    def check_ground_collision(self) -> bool:
        """Check if object is in contact with ground, accounting for camera perspective."""
        # Determine effective ground direction based on camera view
        effective_direction = self.ground.direction
        if self.camera:
            if self.camera.view_direction == 'top':
                effective_direction = 'down'  # View from top, ground is below (y-axis)
            elif self.camera.view_direction == 'side':
                effective_direction = 'left'  # View from side, ground is to the left (x-axis)
            elif self.camera.view_direction == 'back':
                effective_direction = 'down'  # View from back, ground is below (y-axis)
        
        if effective_direction == 'down':
            return self.y + (self.radius if self.shape == 'circle' else self.height/2) >= self.ground.y
        elif effective_direction == 'up':
            return self.y - (self.radius if self.shape == 'circle' else self.height/2) <= self.ground.y
        elif effective_direction == 'left':
            return self.x - (self.radius if self.shape == 'circle' else self.width/2) <= self.ground.x
        elif effective_direction == 'right':
            return self.x + (self.radius if self.shape == 'circle' else self.width/2) >= self.ground.x
        return False

    def collides_with(self, other: 'Object') -> bool:
        """Check if this object collides with another using AABB/circle collision."""
        if self.shape == 'circle' and other.shape == 'circle':
            # Circle-to-circle collision
            dist = math.sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2)
            return dist < (self.radius + other.radius)
        elif self.shape == 'rect' and other.shape == 'rect':
            # Rectangle-to-rectangle (AABB) collision
            self_rect = self.get_rect()
            other_rect = other.get_rect()
            return self_rect.colliderect(other_rect)
        else:
            # Circle-to-rectangle: use closest point on rect to circle center
            if self.shape == 'circle':
                circle = self
                rect_obj = other
            else:
                circle = other
                rect_obj = self
            
            rect = rect_obj.get_rect()
            closest_x = max(rect.left, min(circle.x, rect.right))
            closest_y = max(rect.top, min(circle.y, rect.bottom))
            dist = math.sqrt((circle.x - closest_x) ** 2 + (circle.y - closest_y) ** 2)
            return dist < circle.radius

    def collides_with_wall(self, wall: 'Wall') -> bool:
        """Check if this object collides with a wall."""
        if wall.direction == 'left':
            # Left wall collision: object's left edge
            return self.x - (self.radius if self.shape == 'circle' else self.width/2) <= wall.x
        elif wall.direction == 'right':
            # Right wall collision: object's right edge
            return self.x + (self.radius if self.shape == 'circle' else self.width/2) >= wall.x
        return False

    def resolve_wall_collision(self, wall: 'Wall') -> None:
        """Handle collision response between object and wall."""
        if wall.direction == 'left':
            # Push object away from left wall
            self.x = wall.x + (self.radius if self.shape == 'circle' else self.width/2)
            # Use wall material's elasticity for bounce
            e = wall.material.elasticity
            self.vx = abs(self.vx) * e  # Bounce back to the right
        elif wall.direction == 'right':
            # Push object away from right wall
            self.x = wall.x - (self.radius if self.shape == 'circle' else self.width/2)
            # Use wall material's elasticity for bounce
            e = wall.material.elasticity
            self.vx = -abs(self.vx) * e  # Bounce back to the left

    def resolve_collision(self, other: 'Object') -> None:
        """Handle collision response between two objects using elasticity."""
        # Calculate collision normal and depth
        dx = other.x - self.x
        dy = other.y - self.y
        dist = math.sqrt(dx ** 2 + dy ** 2) if (dx ** 2 + dy ** 2) > 0 else 1e-6
        
        # Normalize collision vector
        nx = dx / dist
        ny = dy / dist
        
        # Relative velocity
        dvx = other.vx - self.vx
        dvy = other.vy - self.vy
        
        # Relative velocity along collision normal
        dvn = dvx * nx + dvy * ny
        
        # Only resolve if objects are moving towards each other
        if dvn < 0:
            # Calculate restitution (bounciness)
            e = min(self.material.elasticity if self.material else 0.2,
                   other.material.elasticity if other.material else 0.2)
            
            # Impulse magnitude
            impulse = -(1 + e) * dvn / (1 / self.mass + 1 / other.mass)
            
            # Apply impulse to both objects
            self.vx -= impulse * nx / self.mass
            self.vy -= impulse * ny / self.mass
            other.vx += impulse * nx / other.mass
            other.vy += impulse * ny / other.mass
            
            # Separate objects to prevent overlap
            overlap = 0.1
            separation = overlap / (1 / self.mass + 1 / other.mass)
            self.x -= separation * nx / self.mass
            self.y -= separation * ny / self.mass
            other.x += separation * nx / other.mass
            other.y += separation * ny / other.mass

    def clamp_to_ground(self) -> None:
        """Prevent object from falling through ground by clamping position, accounting for camera perspective."""
        # Determine effective ground direction based on camera view
        effective_direction = self.ground.direction
        if self.camera:
            if self.camera.view_direction == 'top':
                effective_direction = 'down'  # View from top, ground is below (y-axis)
            elif self.camera.view_direction == 'side':
                effective_direction = 'left'  # View from side, ground is to the left (x-axis)
            elif self.camera.view_direction == 'back':
                effective_direction = 'down'  # View from back, ground is below (y-axis)
        
        if effective_direction == 'down':
            if self.y + (self.radius if self.shape == 'circle' else self.height/2) > self.ground.y:
                self.y = self.ground.y - (self.radius if self.shape == 'circle' else self.height/2)
                if self.vy > 0:
                    self.vy = 0
        elif effective_direction == 'up':
            if self.y - (self.radius if self.shape == 'circle' else self.height/2) < self.ground.y:
                self.y = self.ground.y + (self.radius if self.shape == 'circle' else self.height/2)
                if self.vy < 0:
                    self.vy = 0
        elif effective_direction == 'left':
            if self.x - (self.radius if self.shape == 'circle' else self.width/2) < self.ground.x:
                self.x = self.ground.x + (self.radius if self.shape == 'circle' else self.width/2)
                if self.vx < 0:
                    self.vx = 0
        elif effective_direction == 'right':
            if self.x + (self.radius if self.shape == 'circle' else self.width/2) > self.ground.x:
                self.x = self.ground.x - (self.radius if self.shape == 'circle' else self.width/2)
                if self.vx > 0:
                    self.vx = 0
    
    def update(self, dt: float = 1.0):
        # Update position based on velocity
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Clamp to ground to prevent falling through
        self.clamp_to_ground()

        # Check ground collision
        self.is_grounded = self.check_ground_collision()

        # Apply gravity if enabled
        if self.gravity_direction is not None:
            if self.gravity_direction == "down":
                self.apply_acceleration(0, self.gravity, dt)

        # Apply kinetic friction only when grounded
        if self.is_grounded and self.material is not None:
            # Use ground material's friction coefficient
            friction_coeff = self.ground.material.kinetic_friction
            speed = math.sqrt(self.vx ** 2 + self.vy ** 2)
            
            # Only apply kinetic friction if object is moving
            if speed > 1e-6:
                friction_decel = friction_coeff * self.gravity
                friction_magnitude = friction_decel * self.mass
                # Friction acts opposite to velocity direction
                friction_vx = -self.vx / speed * friction_magnitude / self.mass
                friction_vy = -self.vy / speed * friction_magnitude / self.mass
                self.vx += friction_vx * dt
                self.vy += friction_vy * dt
                # Stop completely if friction brings speed near zero
                if math.sqrt(self.vx ** 2 + self.vy ** 2) < 0.01:
                    self.vx = 0
                    self.vy = 0
    
    def draw(self):
        """Draw the object with camera offset and zoom."""
        # Apply camera offset and zoom
        cam_x = self.camera.x if self.camera else 0
        cam_y = self.camera.y if self.camera else 0
        zoom = self.camera.zoom if self.camera else 1.0
        
        # Calculate screen center and apply zoom offset
        screen_center_x = self.surface.get_width() / 2
        screen_center_y = self.surface.get_height() / 2
        
        # Transform world coordinates to screen
        draw_x = screen_center_x + (self.x - cam_x) * zoom
        draw_y = screen_center_y + (self.y - cam_y) * zoom
        
        if self.shape == "circle":
            pygame.draw.circle(self.surface, self.color, (int(draw_x), int(draw_y)), int(self.radius * zoom))
        elif self.shape == "rect":
            rect = pygame.Rect(int(draw_x - self.width/2 * zoom), int(draw_y - self.height/2 * zoom), 
                              int(self.width * zoom), int(self.height * zoom))
            pygame.draw.rect(self.surface, self.color, rect)
    
    def apply_force(self, fx: float, fy: float, dt: float):
        # Apply impulse: dv = (F/m) * dt
        self.vx += (fx / self.mass) * dt
        self.vy += (fy / self.mass) * dt
    
    def apply_acceleration(self, ax: float, ay: float, dt: float):
        # Apply acceleration over time: dv = a * dt
        self.vx += ax * dt
        self.vy += ay * dt

    def apply_angle_acceleration(self, a: float, angle: float, dt: float):
        """Apply acceleration in a given direction.
        
        Parameters
        ----------
        a : float
            Magnitude of acceleration
        angle : float
            Direction angle in degrees (0° = right, 90° = down)
        dt : float
            Time step
        """
        angle_rad = math.radians(angle)
        ax = a * math.cos(angle_rad)
        ay = a * math.sin(angle_rad)
        self.apply_acceleration(ax, ay, dt)
    
    def get_rect(self) -> pygame.Rect:
        if self.shape == "circle":
            return pygame.Rect(int(self.x - self.radius), int(self.y - self.radius), int(2*self.radius), int(2*self.radius))
        elif self.shape == "rect":
            return pygame.Rect(int(self.x - self.width/2), int(self.y - self.height/2), int(self.width), int(self.height))
        return pygame.Rect(0,0,0,0)

    @property
    def kinetic_energy(self) -> float:
        """Return the current kinetic energy: 0.5 * m * v^2."""
        return 0.5 * self.mass * (self.vx ** 2 + self.vy ** 2)

    def potential_energy(self, gravity: float = 9.8, reference_y: float = 0) -> float:
        """Return the gravitational potential energy.

        Parameters
        ----------
        gravity : float
            Gravitational acceleration (default 9.8 m/s^2).
        reference_y : float
            Height used as the zero of potential energy; by default 0.  Uses
            y-coordinate of the object (assumes increasing downward) so the
            energy is m*g*(reference_y - y).
        """
        return self.mass * gravity * (reference_y - self.y)
    


def test_classes():
    pygame.init()

    Screen_Width = 800
    Screen_Height = 600

    screen = pygame.display.set_mode((Screen_Width, Screen_Height), pygame.RESIZABLE)
    clock = pygame.time.Clock()
    FPS = 60

    # Create camera and ground
    camera = Camera(x=0, y=0, view_direction='top',
                   pan_min_x=-500, pan_max_x=500,
                   pan_min_y=-400, pan_max_y=400,
                   zoom_min=0.5, zoom_max=3.0)
    ground = Ground(MATERIALS['wood'], direction='down', y=500, color=MATERIALS['iron'].color)
    
    # Create walls at camera pan limits
    left_wall = Wall(MATERIALS['iron'], direction='left', x=-500)
    right_wall = Wall(MATERIALS['iron'], direction='right', x=500)
    
    # Create test objects with ground and camera
    test_object1 = Object(screen, 400, 300, 10, 'rect', MATERIALS['special'], 
                         gravity_direction='down', gravity=9.8, ground=ground, camera=camera)
    
    test_object2 = Object(screen, 600, 200, 5, 'circle', MATERIALS['special'], 
                         gravity_direction='down', gravity=9.8, ground=ground, camera=camera, radius=15)
    
    objects = [test_object1, test_object2]

    runtime = True
    while runtime:
        dt = clock.tick(FPS) / 1000.0  # Delta time in seconds
        
        screen.fill(BLACK)
        events = pygame.event.get()
        keys = pygame.key.get_pressed()
        mpos = pygame.mouse.get_pos()
        
        for event in events:
            if event.type == pygame.QUIT:
                runtime = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    runtime = False
                # Toggle camera view with 'V'
                if event.key == pygame.K_v:
                    camera.toggle_view()
                # Apply force upward with 'W'
                if event.key == pygame.K_w:
                    test_object1.apply_acceleration(0, -200, dt)
                # Apply force left with 'A'
                if event.key == pygame.K_a:
                    test_object1.apply_acceleration(-200, 0, dt)
                # Apply force right with 'D'
                if event.key == pygame.K_d:
                    test_object1.apply_acceleration(200, 0, dt)
            # Handle mouse scroll for zoom
            if event.type == pygame.MOUSEWHEEL:
                zoom_delta = event.y * 0.1  # Positive y = scroll up = zoom in
                camera.handle_zoom(zoom_delta)

        # Handle camera movement with arrow keys
        camera.handle_input(keys)
        
        # Update all objects
        for obj in objects:
            obj.update(dt)
        
        # Check collisions between objects
        for i in range(len(objects)):
            for j in range(i + 1, len(objects)):
                if objects[i].collides_with(objects[j]):
                    objects[i].resolve_collision(objects[j])
        
        # Check collisions with walls
        walls = [left_wall, right_wall]
        for obj in objects:
            for wall in walls:
                if obj.collides_with_wall(wall):
                    obj.resolve_wall_collision(wall)
        
        # Draw ground, walls, and objects
        ground.draw(screen, camera)
        left_wall.draw(screen, camera)
        right_wall.draw(screen, camera)
        for obj in objects:
            obj.draw()

        
        
        # Display debug info
        font = pygame.font.Font(None, 20)
        info_text = [
            f"View: {camera.view_direction.upper()} | Camera: ({int(camera.x)}, {int(camera.y)}) | Zoom: {camera.zoom:.2f}x",
            f"Object 1 (Special Rect): ({int(test_object1.x)}, {int(test_object1.y)}) | V: ({test_object1.vx:.1f}, {test_object1.vy:.1f}) | Grounded: {test_object1.is_grounded}",
            f"Object 2 (Special Circle): ({int(test_object2.x)}, {int(test_object2.y)}) | V: ({test_object2.vx:.1f}, {test_object2.vy:.1f}) | Grounded: {test_object2.is_grounded}",
            f"Colliding: {test_object1.collides_with(test_object2)}",
            "Controls: WASD=Move Rect, V=Toggle View, Arrow Keys=Pan Camera (limits: X[-500,500] Y[-400,400]), Scroll=Zoom [0.5-3.0x], ESC=Quit"
        ]
        for i, text in enumerate(info_text):
            surf = font.render(text, True, WHITE)
            screen.blit(surf, (10, 10 + i * 22))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    test_classes()
