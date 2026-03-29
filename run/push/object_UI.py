from math import *
import pygame
import random
from typing import *

from constants import EASING_LIST

class Frame:
    """Styled rectangle container used as a simple frame or panel.

    Features:
    - Solid color or gradient (vertical/horizontal)
    - Border with thickness and radius
    - Optional drop shadow (offset + color)
    - Optional background image (scaled to fit)
    - Alpha support
    """

    def __init__(self, screen: pygame.Surface, x: int, y: int, width: int, height: int,
                 color: Tuple[int, int, int] = (255, 255, 255), *,
                 gradient: Optional[Tuple[str, Tuple[int, int, int], Tuple[int, int, int]]] = None,
                 border_color: Optional[Tuple[int, int, int]] = None,
                 border_thickness: int = 0,
                 border_radius: int = 0,
                 shadow: Optional[Tuple[int, int, Tuple[int, int, int], int]] = None,
                 image_path: Optional[str] = None,
                 alpha: int = 255, children: Optional[List] = [], id: Optional[str] = None):
        self.id = id
        self.rect = pygame.Rect(x, y, width, height)
        self.screen = screen
        self.color = color
        self.children: List = children
        # gradient = (direction, start_color, end_color) where direction is 'vertical'|'horizontal'
        self.gradient = gradient
        self.border_color = border_color
        self.border_thickness = border_thickness
        self.border_radius = border_radius
        # shadow = (offset_x, offset_y, color, spread) - spread unused but reserved
        self.shadow = shadow
        self.image_path = image_path
        self.image: Optional[pygame.Surface] = None
        self.alpha = max(0, min(255, int(alpha)))
        # Store only relative offsets (child position relative to this frame's origin)
        self._children_relative_position: List[Tuple[int, int]] = []

        for child in self.children:
            self._children_relative_position.append((child.x, child.y))

        if self.image_path:
            try:
                img = pygame.image.load(self.image_path).convert_alpha()
                self.image = pygame.transform.smoothscale(img, (self.rect.width, self.rect.height))
            except Exception:
                self.image = None

    @property
    def x(self) -> int:
        """Get the x coordinate."""
        return self.rect.x
    
    @x.setter
    def x(self, value: int):
        """Set the x coordinate."""
        self.rect.x = value
    
    @property
    def y(self) -> int:
        """Get the y coordinate."""
        return self.rect.y
    
    @y.setter
    def y(self, value: int):
        """Set the y coordinate."""
        self.rect.y = value

    # --- setters ---
    def set_color(self, color: Tuple[int, int, int]):
        self.color = color

    def set_gradient(self, direction: str, start_color: Tuple[int, int, int], end_color: Tuple[int, int, int]):
        self.gradient = (direction, start_color, end_color)

    def set_border(self, color: Tuple[int, int, int], thickness: int = 1, radius: int = 0):
        self.border_color = color
        self.border_thickness = thickness
        self.border_radius = radius

    def set_shadow(self, offset_x: int, offset_y: int, color: Tuple[int, int, int], spread: int = 0):
        self.shadow = (offset_x, offset_y, color, spread)

    def set_image(self, image_path: str):
        self.image_path = image_path
        try:
            img = pygame.image.load(self.image_path).convert_alpha()
            self.image = pygame.transform.smoothscale(img, (self.rect.width, self.rect.height))
        except Exception:
            self.image = None
    
    def add_child(self, child: 'Frame') -> 'Frame':
        """Add a child Frame. Child position is relative to this Frame.

        This records the initial relative offset so `update()` can
        keep the child's absolute position synced to the parent.
        """
        # Ensure parent link
        child.parent_container = self
        self.children.append(child)
        self._children_relative_position.append((child.x, child.y))
        return child
    
    def update(self, delta_time: float):
        """Update Frame and children recursively. Child positions stay relative."""
        # Sync child positions to maintain relative positioning
        for i, child in enumerate(self.children):
            if i < len(self._children_relative_position):
                rel_x, rel_y = self._children_relative_position[i]
                child.x = self.x + rel_x
                child.y = self.y + rel_y
        
        # Update all children with their relative positions maintained
        for child in self.children:
            if hasattr(child, 'update'):
                child.update(delta_time)

    # --- internal helpers ---
    def _draw_gradient(self, target_surf: pygame.Surface, rect: pygame.Rect, direction: str, start: Tuple[int, int, int], end: Tuple[int, int, int]):
        w, h = rect.width, rect.height
        grad_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        if direction == 'vertical':
            for y in range(h):
                t = y / max(1, h - 1)
                r = int(start[0] + (end[0] - start[0]) * t)
                g = int(start[1] + (end[1] - start[1]) * t)
                b = int(start[2] + (end[2] - start[2]) * t)
                pygame.draw.line(grad_surf, (r, g, b), (0, y), (w, y))
        else:  # horizontal
            for x in range(w):
                t = x / max(1, w - 1)
                r = int(start[0] + (end[0] - start[0]) * t)
                g = int(start[1] + (end[1] - start[1]) * t)
                b = int(start[2] + (end[2] - start[2]) * t)
                pygame.draw.line(grad_surf, (r, g, b), (x, 0), (x, h))
        grad_surf.set_alpha(self.alpha)
        target_surf.blit(grad_surf, rect.topleft)

    def draw(self):
        # Frame draws directly onto its provided surface (`self.screen`).
        if not hasattr(self, 'screen') or self.screen is None:
            return

        surf = self.screen
        dx, dy = self.rect.topleft

        # Draw shadow first (simple solid offset rectangle)
        if self.shadow:
            sx, sy, scolor, _ = self.shadow
            shadow_rect = pygame.Rect(dx + sx, dy + sy, self.rect.width, self.rect.height)
            shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
            # ensure color tuple has alpha
            try:
                shadow_surf.fill(scolor + (80,))
            except Exception:
                shadow_surf.fill((0, 0, 0, 80))
            surf.blit(shadow_surf, shadow_rect.topleft)

        # If an image is provided, blit it (respect border_radius by drawing to a surface if needed)
        if self.image:
            img = self.image.copy()
            if self.alpha < 255:
                img.set_alpha(self.alpha)
            surf.blit(img, (dx, dy))
        else:
            # Draw background: gradient or solid
            draw_rect = pygame.Rect(dx, dy, self.rect.width, self.rect.height)
            if self.gradient:
                direction, start_c, end_c = self.gradient
                self._draw_gradient(surf, draw_rect, direction, start_c, end_c)
            else:
                # solid fill
                if self.alpha < 255:
                    tmp = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
                    try:
                        tmp.fill(self.color + (self.alpha,))
                    except Exception:
                        tmp.fill((self.color[0], self.color[1], self.color[2], self.alpha))
                    surf.blit(tmp, draw_rect.topleft)
                else:
                    if type(surf) == Frame:
                        pygame.draw.rect(surf.screen, self.color, draw_rect, border_radius=self.border_radius)
                    else:
                        pygame.draw.rect(surf, self.color, draw_rect, border_radius=self.border_radius)

        # Border (draw on top)
        if self.border_color and self.border_thickness > 0:

            if type(surf) == Frame:
                pygame.draw.rect(surf.screen, self.border_color, (dx, dy, self.rect.width, self.rect.height), self.border_thickness, border_radius=self.border_radius)
            else:
                pygame.draw.rect(surf, self.border_color, (dx, dy, self.rect.width, self.rect.height), self.border_thickness, border_radius=self.border_radius)
        
        # Draw all child frames (positioned relative to this frame)
        for child in self.children:
            child.draw()        

from typing import Union, List, Tuple, Optional
import pygame

class Object:
    class Alignments:
        LEFT = 'left'
        CENTER = 'center'
        RIGHT = 'right'
        TOP = 'top'
        MIDDLE = 'middle'
        BOTTOM = 'bottom'
        TOP_LEFT = 'top_left'
        TOP_RIGHT = 'top_right'
        BOTTOM_LEFT = 'bottom_left'
        BOTTOM_RIGHT = 'bottom_right'

    def __init__(self, parent_container: Union[pygame.Surface, 'Frame', 'Object'], 
                 x: int, y: int, width: int, height: int, **kwargs):
        self.id = kwargs.get('id', None)
        self.rect = pygame.Rect(x, y, width, height)
        # remember original user-specified coordinates; used by _apply_alignment
        self._base_x = x
        self._base_y = y
        self.parent_container = parent_container
        self.kwargs = kwargs
        self.children: List['Object'] = self.kwargs.get('children', [])
        
        # Only keep relative offsets (child position relative to this object's origin)
        self._children_relative_position: List[Tuple[int, int]] = []

        # Store initial relative positions for children
        for child in self.children:
            self._children_relative_position.append((child.x, child.y))
            child.parent_container = self

        self._process_kwargs()
        
        # Auto-register as child if parent is a Frame
        if hasattr(parent_container, 'add_child') and hasattr(parent_container, '__class__'):
            if parent_container.__class__.__name__ == 'Frame':
                parent_container.add_child(self)
    
    @property
    def x(self) -> int:
        """Get the x coordinate."""
        return self.rect.x
    
    @x.setter
    def x(self, value: int):
        """Set the x coordinate and update children positions."""
        old_x = self.rect.x
        self.rect.x = value
        # Update children to maintain relative positioning
        delta_x = value - old_x
        for child in self.children:
            child.x += delta_x
    
    @property
    def y(self) -> int:
        """Get the y coordinate."""
        return self.rect.y
    
    @y.setter
    def y(self, value: int):
        """Set the y coordinate and update children positions."""
        old_y = self.rect.y
        self.rect.y = value
        # Update children to maintain relative positioning
        delta_y = value - old_y
        for child in self.children:
            child.y += delta_y
    
    @property
    def width(self) -> int:
        """Get the width."""
        return self.rect.width
    
    @width.setter
    def width(self, value: int):
        """Set the width."""
        self.rect.width = max(0, value)  # Ensure non-negative
    
    @property
    def height(self) -> int:
        """Get the height."""
        return self.rect.height
    
    @height.setter
    def height(self, value: int):
        """Set the height."""
        self.rect.height = max(0, value)  # Ensure non-negative
    
    def _apply_alignment(self):
        """Adjust rect position based on alignment setting.
        
        The coordinates supplied when the object is created are stored in
        ``_base_x``/``_base_y``.  This method always recalculates the
        top‑left ``rect`` position from those original values, so it is
        safe to call multiple times (e.g. subclasses may invoke
        ``_process_kwargs`` again).  Alignment types are interpreted as
        follows:

        * ``TOP_LEFT`` – x,y is the top-left (default, no change)
        * ``TOP_RIGHT`` – x,y is the top-right
        * ``TOP`` – x,y is the top-center
        * ``BOTTOM_LEFT`` – x,y is the bottom-left
        * ``BOTTOM_RIGHT`` – x,y is the bottom-right
        * ``BOTTOM`` – x,y is the bottom-center
        * ``LEFT`` – x,y is the left-middle
        * ``RIGHT`` – x,y is the right-middle
        * ``CENTER`` – x,y is the center
        * ``MIDDLE`` – vertical center (combine with other horizontal
          alignments if needed)
        """
        # start from the stored base coordinates so repeated calls are safe
        bx = getattr(self, '_base_x', self.rect.x)
        by = getattr(self, '_base_y', self.rect.y)

        new_x = bx
        new_y = by

        if self.align == self.Alignments.TOP_LEFT:
            # leave new_x/new_y unchanged
            pass
        elif self.align == self.Alignments.TOP_RIGHT:
            new_x = bx - self.rect.width
        elif self.align == self.Alignments.TOP:
            new_x = bx - self.rect.width / 2
        elif self.align == self.Alignments.BOTTOM_LEFT:
            new_y = by - self.rect.height
        elif self.align == self.Alignments.BOTTOM_RIGHT:
            new_x = bx - self.rect.width
            new_y = by - self.rect.height
        elif self.align == self.Alignments.BOTTOM:
            new_x = bx - self.rect.width / 2
            new_y = by - self.rect.height
        elif self.align == self.Alignments.LEFT:
            new_y = by - self.rect.height / 2
        elif self.align == self.Alignments.RIGHT:
            new_x = bx - self.rect.width
            new_y = by - self.rect.height / 2
        elif self.align == self.Alignments.CENTER:
            # center of rect at (bx, by)
            new_x = bx - self.rect.width / 2
            new_y = by - self.rect.height / 2
        elif self.align == self.Alignments.MIDDLE:
            # vertical centre only
            new_y = by - self.rect.height / 2

        # apply final coordinates (convert to int to avoid floats)
        self.rect.x = int(new_x)
        self.rect.y = int(new_y)
    
    def _process_kwargs(self):
        """Process and validate kwargs for UI element."""
        try:
            # Type
            self.type = self.kwargs.get('type', 'generic')
            
            # Alignment
            self.align = self.kwargs.get('align', self.Alignments.TOP_LEFT)
            self._apply_alignment()
            
            # Display Properties
            self.color: Tuple[int, int, int] = self.kwargs.get('color', (255, 255, 255))
            self.background_color: Optional[Tuple[int, int, int]] = self.kwargs.get('background_color', self.color)
            
            # Border properties
            self.border: Optional[Tuple[Tuple[int, int, int], int, int]] = self.kwargs.get('border', None)
            if self.border:
                self.border_color: Tuple[int, int, int] = self.border[0]
                self.border_thickness: int = max(0, self.border[1])
                self.border_radius: int = max(0, self.border[2])
            else:
                self.border_color: Tuple[int, int, int] = self.kwargs.get('border_color', (0, 0, 0))
                self.border_thickness: int = max(0, self.kwargs.get('border_thickness', 0))
                self.border_radius: int = max(0, self.kwargs.get('border_radius', 0))
            
            self.respective_border: bool = self.kwargs.get('respective_border', False)
            self.respective_border_included_in_hitbox: bool = self.kwargs.get('border_hitbox', True)
            
            # Opacity/Alpha
            self.opacity: int = max(0, min(255, self.kwargs.get('opacity', 255)))
            
            # Shadow properties
            self.shadow: bool = self.kwargs.get('shadow', False)
            self.shadow_color: Tuple[int, int, int] = self.kwargs.get('shadow_color', (0, 0, 0))
            self.shadow_offset: Tuple[int, int] = self.kwargs.get('shadow_offset', (5, 5))
            self.shadow_blur: int = max(0, self.kwargs.get('shadow_blur', 0))
            
            # Padding (internal spacing)
            self.padding: Union[int, Tuple[int, int, int, int]] = self.kwargs.get('padding', 0)
            if isinstance(self.padding, int):
                self.padding = (self.padding, self.padding, self.padding, self.padding)  # top, right, bottom, left
            
            # Margin (external spacing)
            self.margin: Union[int, Tuple[int, int, int, int]] = self.kwargs.get('margin', 0)
            if isinstance(self.margin, int):
                self.margin = (self.margin, self.margin, self.margin, self.margin)  # top, right, bottom, left
            
            # Text properties
            self.text: str = self.kwargs.get('text', '')
            self.font_name: str = self.kwargs.get('font_name', 'Arial')
            self.font_size: int = max(1, self.kwargs.get('font_size', 20))
            self.font_bold: bool = self.kwargs.get('font_bold', False)
            self.font_italic: bool = self.kwargs.get('font_italic', False)
            
            # Create font object with proper error handling
            try:
                self.font = pygame.font.SysFont(self.font_name, self.font_size, self.font_bold, self.font_italic)
            except Exception as e:
                print(f"[ERROR] Failed to load font '{self.font_name}' size {self.font_size}: {e}")
                print(f"[WARNING] Falling back to default Arial font")
                self.font = pygame.font.SysFont('Arial', self.font_size, self.font_bold, self.font_italic)
            
            self.font_color: Tuple[int, int, int] = self.kwargs.get('font_color', (0, 0, 0))
            self.text_align: str = self.kwargs.get('text_align', 'left')  # left, center, right
            
            # Visibility
            self.visible: bool = self.kwargs.get('visible', True)
            self.enabled: bool = self.kwargs.get('enabled', True)
            
            # Z-index for layering
            self.z_index: int = self.kwargs.get('z_index', 0)
            
            # Image/Texture support
            self.image: Optional[pygame.Surface] = self.kwargs.get('image', None)
            self.image_path: Optional[str] = self.kwargs.get('image_path', None)
            if self.image_path and not self.image:
                try:
                    self.image = pygame.image.load(self.image_path)
                except Exception as e:
                    print(f"[ERROR] Failed to load image '{self.image_path}': {e}")
            
            # Rotation
            self.rotation: float = self.kwargs.get('rotation', 0.0)
            
            # Scale
            self.scale: float = max(0.1, self.kwargs.get('scale', 1.0))
                
        except Exception as e:
            print(f"[ERROR] Error in _process_kwargs: {e}")
            print(f"[DEBUG] kwargs: {self.kwargs}")
            raise
    
    def draw(self):
        """Draw the object and its children."""
        if not self.visible:
            return
        
        surface = self.get_surface()
        if not surface:
            print("[WARNING] Parent container must be drawable.")
            return
        
        draw_pos = self.get_draw_position()
        draw_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
        
        # Draw shadow if enabled
        if self.shadow:
            shadow_rect = draw_rect.copy()
            shadow_rect.x += self.shadow_offset[0]
            shadow_rect.y += self.shadow_offset[1]
            pygame.draw.rect(surface, self.shadow_color, shadow_rect, border_radius=self.border_radius)
        
        # Draw background
        if self.opacity < 255:
            # Create temporary surface with alpha
            temp_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            bg_color = (*self.background_color, self.opacity)
            if self.border_radius > 0:
                pygame.draw.rect(temp_surface, bg_color, temp_surface.get_rect(), 
                               border_radius=self.border_radius)
            else:
                pygame.draw.rect(temp_surface, bg_color, temp_surface.get_rect())
            surface.blit(temp_surface, draw_pos)
        else:
            if self.border_radius > 0:
                pygame.draw.rect(surface, self.background_color, draw_rect, 
                               border_radius=self.border_radius)
            else:
                pygame.draw.rect(surface, self.background_color, draw_rect)
        
        # Draw border
        if self.border_thickness > 0:
            if self.respective_border:
                # Border grows outward
                border_rect = pygame.Rect(
                    draw_rect.x - self.border_thickness,
                    draw_rect.y - self.border_thickness,
                    draw_rect.width + 2 * self.border_thickness,
                    draw_rect.height + 2 * self.border_thickness
                )
                if self.border_radius > 0:
                    pygame.draw.rect(surface, self.border_color, border_rect, 
                                   self.border_thickness, border_radius=self.border_radius)
                else:
                    pygame.draw.rect(surface, self.border_color, border_rect, 
                                   self.border_thickness)
            else:
                # Border grows inward
                if self.border_radius > 0:
                    pygame.draw.rect(surface, self.border_color, draw_rect, 
                                   self.border_thickness, border_radius=self.border_radius)
                else:
                    pygame.draw.rect(surface, self.border_color, draw_rect, 
                                   self.border_thickness)
        
        # Draw image if present
        if self.image:
            img_rect = self.image.get_rect()
            img_rect.center = draw_rect.center
            surface.blit(self.image, img_rect)
        
        # Draw text if present
        if self.text:
            text_surface = self.font.render(self.text, True, self.font_color)
            text_rect = text_surface.get_rect()
            
            # Apply text alignment
            if self.text_align == 'center':
                text_rect.center = draw_rect.center
            elif self.text_align == 'right':
                text_rect.midright = draw_rect.midright
                text_rect.x -= self.padding[1]  # right padding
            else:  # left
                text_rect.midleft = draw_rect.midleft
                text_rect.x += self.padding[3]  # left padding
            
            surface.blit(text_surface, text_rect)
        
        # Draw all children (sorted by z-index)
        sorted_children = sorted(self.children, key=lambda c: getattr(c, 'z_index', 0))
        for child in sorted_children:
            child.draw()

    def update(self, delta_time: float):
        """Update the UI element and children recursively."""
        if not self.enabled:
            return
        
        # Sync child positions to maintain relative positioning
        for i, child in enumerate(self.children):
            if i < len(self._children_relative_position):
                rel_x, rel_y = self._children_relative_position[i]
                child.rect.x = self.rect.x + rel_x
                child.rect.y = self.rect.y + rel_y
        
        # Update all children with their relative positions maintained
        for child in self.children:
            if hasattr(child, 'update'):
                child.update(delta_time)

    def get_surface(self) -> Optional[pygame.Surface]:
        """Get the surface to draw on."""
        if isinstance(self.parent_container, pygame.Surface):
            return self.parent_container
        elif hasattr(self.parent_container, 'screen'):
            # Parent is likely a Frame
            return self.parent_container.screen
        elif hasattr(self.parent_container, 'get_surface'):
            # Recursively get surface from parent Object
            return self.parent_container.get_surface()
        return None
    
    def add_child(self, element: 'Object'):
        """Add a child element. The child's position will be relative to this element."""
        element.parent_container = self
        if element not in self.children:
            self.children.append(element)
            self._children_relative_position.append((element.x - self.x, element.y - self.y))
        return element
    
    def remove_child(self, element: 'Object'):
        """Remove a child element."""
        if element in self.children:
            idx = self.children.index(element)
            self.children.remove(element)
            if idx < len(self._children_relative_position):
                self._children_relative_position.pop(idx)
            element.parent_container = None
    
    def get_draw_position(self) -> Tuple[int, int]:
        """Get the absolute position to draw at, accounting for all parent offsets recursively."""
        if hasattr(self.parent_container, 'rect') and hasattr(self.parent_container, '__class__'):
            if self.parent_container.__class__.__name__ == 'Frame':
                return (self.rect.x + self.parent_container.rect.x, 
                        self.rect.y + self.parent_container.rect.y)
        
        if hasattr(self.parent_container, 'get_draw_position'):
            # Recursively get parent's draw position and add our relative position
            parent_pos = self.parent_container.get_draw_position()
            return (self.rect.x + parent_pos[0],
                    self.rect.y + parent_pos[1])
        
        # If parent is a raw pygame.Surface (no Frame or Object wrapper)
        return (self.rect.x, self.rect.y)
    
    def contains_point(self, point: Tuple[int, int]) -> bool:
        """Check if a point is inside this object's hitbox."""
        x, y = point
        draw_pos = self.get_draw_position()
        
        hitbox = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
        
        # Expand hitbox if respective border is included
        if self.respective_border and self.respective_border_included_in_hitbox:
            hitbox.inflate_ip(2 * self.border_thickness, 2 * self.border_thickness)
        
        return hitbox.collidepoint(x, y)
    
    def get_absolute_rect(self) -> pygame.Rect:
        """Get the absolute rect accounting for parent positions."""
        draw_pos = self.get_draw_position()
        return pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)



class TextInput(Object):
    """Text input field with cursor, text editing, selection, and clipboard support.

    Supports optional multiline editing when constructed with ``multiline=True``.  In
    multiline mode the return/enter key inserts a newline, and basic vertical scrolling
    is provided so the cursor remains in view.  Multiline input is intended for
    simple code editing; advanced features such as full multi-line selection are not
    implemented (selection is disabled when multiline=True).
    """
    
    def __init__(self, parent_container: Union[pygame.Surface, Frame], x: int, y: int, 
                 width: int, height: int, **kwargs):
        super().__init__(parent_container, x, y, width, height, **kwargs)
        # Keep actual text content separate from placeholder
        self.text_content = ''
        self.placeholder = kwargs.get('placeholder', 'Enter text...')
        self.cursor_pos = len(self.text_content)
        self.is_focused = False
        self.is_active = False
        # maximum number of characters (None for unlimited)
        self.max_length = kwargs.get('max_length', None)
        self.background_color = kwargs.get('color', (255, 255, 255))
        self.border_color = kwargs.get('border_color', (0, 0, 0))
        self.border_thickness = kwargs.get('border_thickness', 1)
        self.padding = kwargs.get('padding', 5)
        self.font_size = kwargs.get('font_size', 16)
        self.font_name = kwargs.get('font_name', 'Arial')
        self.font_color = kwargs.get('font_color', (0, 0, 0))
        self.cursor_color = kwargs.get('cursor_color', (0, 0, 0))
        self.cursor_width = kwargs.get('cursor_width', 2)
        self.cursor_visible = True
        self.cursor_blink_timer = 0
        self.cursor_blink_speed = 0.5  # seconds
        
        # Selection support
        self.selection_start: Optional[int] = None
        self.selection_end: Optional[int] = None
        self.selection_color = kwargs.get('selection_color', (100, 150, 255))
        
        # Multiline support
        self.multiline = kwargs.get('multiline', False)
        self.scroll_offset = 0  # horizontal offset
        self.scroll_offset_y = 0  # vertical offset (used in multiline mode)
        
        # Click handling
        self.last_click_time = 0
        self.double_click_threshold = 0.3  # seconds
        self.mouse_down = False
        self.drag_start_pos: Optional[int] = None
        
        # Auto-register as child if parent is a Frame
        if isinstance(self.parent_container, Frame):
            self.parent_container.add_child(self)
    
    def _get_cursor_pos_from_mouse(self, mouse_x: int, mouse_y: int = None) -> int:
        """Calculate cursor position from mouse coordinates.

        In single-line mode only the horizontal position matters; in multiline mode the
        vertical position determines which line is clicked and the horizontal position is
        computed relative to that line.
        """
        draw_pos = self.get_draw_position()
        font = pygame.font.SysFont(self.font_name, self.font_size)
        # Ensure padding is an int (it's stored as tuple: top, right, bottom, left)
        left_padding = self.padding[3] if isinstance(self.padding, tuple) else self.padding
        
        if not self.multiline or mouse_y is None:
            click_x = mouse_x - (draw_pos[0] + left_padding) + self.scroll_offset
            for i in range(len(self.text_content) + 1):
                text_width = font.size(self.text_content[:i])[0]
                next_width = font.size(self.text_content[:i+1])[0] if i < len(self.text_content) else text_width
                if click_x <= (text_width + next_width) / 2:
                    return i
            return len(self.text_content)
        else:
            # multiline: determine line index from mouse_y
            lines = self.text_content.split('\n') if self.text_content else ['']
            # compute click relative to drawing area and scroll
            click_y = mouse_y - draw_pos[1] + self.scroll_offset_y
            line_height = font.get_height()
            line_idx = int(click_y // line_height) if line_height > 0 else 0
            line_idx = max(0, min(line_idx, len(lines) - 1))
            line_text = lines[line_idx]
            click_x = mouse_x - (draw_pos[0] + left_padding) + self.scroll_offset
            # find cursor position within the chosen line
            for i in range(len(line_text) + 1):
                text_width = font.size(line_text[:i])[0]
                next_width = font.size(line_text[:i+1])[0] if i < len(line_text) else text_width
                if click_x <= (text_width + next_width) / 2:
                    # translate to global position
                    prefix = sum(len(l) + 1 for l in lines[:line_idx])
                    return prefix + i
            return len(self.text_content)
    
    def _select_word_at_cursor(self):
        """Select the word at the current cursor position."""
        if not self.text_content:
            return
        
        # Find word boundaries
        start = self.cursor_pos
        end = self.cursor_pos
        
        # Move start back to beginning of word
        while start > 0 and self.text_content[start - 1].isalnum():
            start -= 1
        
        # Move end forward to end of word
        while end < len(self.text_content) and self.text_content[end].isalnum():
            end += 1
        
        if start < end:
            self.selection_start = start
            self.selection_end = end
            self.cursor_pos = end
    
    def _delete_selection(self):
        """Delete selected text and return True if something was deleted."""
        if self.selection_start is not None and self.selection_end is not None:
            start = min(self.selection_start, self.selection_end)
            end = max(self.selection_start, self.selection_end)
            self.text_content = self.text_content[:start] + self.text_content[end:]
            self.cursor_pos = start
            self.selection_start = None
            self.selection_end = None
            self._update_scroll()
            return True
        return False
    
    def _get_selected_text(self) -> str:
        """Get the currently selected text."""
        if self.selection_start is not None and self.selection_end is not None:
            start = min(self.selection_start, self.selection_end)
            end = max(self.selection_start, self.selection_end)
            return self.text_content[start:end]
        return ""
    
    def _copy_to_clipboard(self):
        """Copy selected text to clipboard."""
        selected = self._get_selected_text()
        if selected:
            try:
                pygame.scrap.put(pygame.SCRAP_TEXT, selected.encode('utf-8'))
            except:
                pass  # Clipboard might not be available
    
    def _paste_from_clipboard(self):
        """Paste text from clipboard."""
        try:
            if pygame.scrap.get(pygame.SCRAP_TEXT):
                clipboard_text = pygame.scrap.get(pygame.SCRAP_TEXT).decode('utf-8', errors='ignore')
                # Remove newlines and unprintable characters
                clipboard_text = ''.join(c for c in clipboard_text if c.isprintable() and c != '\n' and c != '\r')
                
                # Delete selection if any
                self._delete_selection()
                
                # Insert clipboard text
                if self.max_length is None:
                    remaining_space = len(clipboard_text)
                else:
                    remaining_space = self.max_length - len(self.text_content)
                text_to_insert = clipboard_text[:remaining_space]
                
                self.text_content = (self.text_content[:self.cursor_pos] + 
                                    text_to_insert + 
                                    self.text_content[self.cursor_pos:])
                self.cursor_pos += len(text_to_insert)
                self._update_scroll()
        except:
            pass  # Clipboard might not be available
    
    def _update_scroll(self):
        """Update scroll offsets (horizontal and vertical) to keep cursor visible."""
        font = pygame.font.SysFont(self.font_name, self.font_size)

        # Determine cursor coordinates
        if not self.multiline:
            cursor_x = font.size(self.text_content[:self.cursor_pos])[0]
            # horizontal behaviour same as before
            pad_val = self.padding[3] if isinstance(self.padding, tuple) else self.padding
            text_width = self.rect.width - (2 * pad_val)
            margin = text_width * 0.1
            if cursor_x - self.scroll_offset > text_width - margin:
                self.scroll_offset = cursor_x - text_width + margin
            if cursor_x - self.scroll_offset < margin:
                self.scroll_offset = max(0, cursor_x - margin)
            total_text_width = font.size(self.text_content)[0]
            if total_text_width <= text_width:
                self.scroll_offset = 0
            else:
                max_scroll = max(0, total_text_width - text_width)
                self.scroll_offset = min(self.scroll_offset, max_scroll)
            self.scroll_offset = max(0, self.scroll_offset)
        else:
            # multiline scrolling
            lines = self.text_content.split('\n')
            prefix = self.text_content[:self.cursor_pos]
            line_idx = prefix.count('\n')
            col = len(prefix.split('\n')[-1])
            # horizontal offset like single-line but only relative to current line
            line_text = lines[line_idx] if line_idx < len(lines) else ''
            cursor_x = font.size(line_text[:col])[0]

            pad_val = self.padding[3] if isinstance(self.padding, tuple) else self.padding
            text_width = self.rect.width - (2 * pad_val)
            margin = text_width * 0.1
            if cursor_x - self.scroll_offset > text_width - margin:
                self.scroll_offset = cursor_x - text_width + margin
            if cursor_x - self.scroll_offset < margin:
                self.scroll_offset = max(0, cursor_x - margin)
            total_text_width = max((font.size(l)[0] for l in lines), default=0)
            if total_text_width <= text_width:
                self.scroll_offset = 0
            else:
                max_scroll = max(0, total_text_width - text_width)
                self.scroll_offset = min(self.scroll_offset, max_scroll)
            self.scroll_offset = max(0, self.scroll_offset)

            # vertical scrolling
            cursor_y = line_idx * font.get_height()
            visible_height = self.rect.height
            v_margin = visible_height * 0.1
            if cursor_y - self.scroll_offset_y > visible_height - v_margin:
                self.scroll_offset_y = cursor_y - visible_height + v_margin
            if cursor_y - self.scroll_offset_y < v_margin:
                self.scroll_offset_y = max(0, cursor_y - v_margin)
            total_height = len(lines) * font.get_height()
            if total_height <= visible_height:
                self.scroll_offset_y = 0
            else:
                max_scroll_y = total_height - visible_height
                self.scroll_offset_y = min(self.scroll_offset_y, max_scroll_y)
            self.scroll_offset_y = max(0, self.scroll_offset_y)
    
    def handle_event(self, event: pygame.event.EventType):
        """Handle text input events."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            draw_pos = self.get_draw_position()
            abs_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
            
            if abs_rect.collidepoint(event.pos):
                current_time = pygame.time.get_ticks() / 1000.0
                
                # Check for double-click
                if current_time - self.last_click_time < self.double_click_threshold:
                    self._select_word_at_cursor()
                    self.last_click_time = 0  # Reset to prevent triple-click issues
                else:
                    self.is_focused = True
                    self.cursor_pos = self._get_cursor_pos_from_mouse(event.pos[0], event.pos[1])
                    
                    # Clear selection if not holding shift
                    if not (pygame.key.get_mods() & pygame.KMOD_SHIFT):
                        self.selection_start = None
                        self.selection_end = None
                    else:
                        # Start/continue selection with shift-click
                        if self.selection_start is None:
                            self.selection_start = self.cursor_pos
                        self.selection_end = self.cursor_pos
                    
                    self.mouse_down = True
                    self.drag_start_pos = self.cursor_pos
                    self.last_click_time = current_time
            else:
                self.is_focused = False
                self.selection_start = None
                self.selection_end = None
        
        elif event.type == pygame.MOUSEBUTTONUP:
            self.mouse_down = False
            self.drag_start_pos = None
        
        elif event.type == pygame.MOUSEMOTION:
            # Handle click-and-drag text selection
            if self.mouse_down and self.is_focused:
                draw_pos = self.get_draw_position()
                abs_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
                
                if abs_rect.collidepoint(event.pos):
                    new_pos = self._get_cursor_pos_from_mouse(event.pos[0], event.pos[1])
                    if new_pos != self.cursor_pos:
                        if self.drag_start_pos is not None:
                            self.selection_start = self.drag_start_pos
                            self.selection_end = new_pos
                        self.cursor_pos = new_pos
        
        elif event.type == pygame.KEYDOWN and self.is_focused:
            shift_pressed = event.mod & pygame.KMOD_SHIFT
            ctrl_pressed = event.mod & pygame.KMOD_CTRL
            
            # Handle Ctrl shortcuts
            if ctrl_pressed:
                if event.key == pygame.K_a:  # Select all
                    if self.text_content:
                        self.selection_start = 0
                        self.selection_end = len(self.text_content)
                        self.cursor_pos = len(self.text_content)
                    return
                elif event.key == pygame.K_c:  # Copy
                    self._copy_to_clipboard()
                    return
                elif event.key == pygame.K_x:  # Cut
                    self._copy_to_clipboard()
                    self._delete_selection()
                    return
                elif event.key == pygame.K_v:  # Paste
                    self._paste_from_clipboard()
                    return
                elif event.key == pygame.K_BACKSPACE:  # Delete previous word
                    if not self._delete_selection():
                        if self.cursor_pos > 0:
                            # Find start of previous word
                            pos = self.cursor_pos - 1
                            # Skip any non-alphanumeric characters
                            while pos > 0 and not self.text_content[pos].isalnum():
                                pos -= 1
                            # Delete the word (alphanumeric characters)
                            while pos > 0 and self.text_content[pos - 1].isalnum():
                                pos -= 1
                            self.text_content = self.text_content[:pos] + self.text_content[self.cursor_pos:]
                            self.cursor_pos = pos
                    self._update_scroll()
                    return
                elif event.key == pygame.K_DELETE:  # Delete next word
                    if not self._delete_selection():
                        if self.cursor_pos < len(self.text_content):
                            # Find end of next word
                            pos = self.cursor_pos
                            # Skip any non-alphanumeric characters
                            while pos < len(self.text_content) and not self.text_content[pos].isalnum():
                                pos += 1
                            # Delete the word (alphanumeric characters)
                            while pos < len(self.text_content) and self.text_content[pos].isalnum():
                                pos += 1
                            self.text_content = self.text_content[:self.cursor_pos] + self.text_content[pos:]
                    self._update_scroll()
                    return
            
            # Handle backspace and delete
            if event.key == pygame.K_BACKSPACE:
                if not self._delete_selection():
                    if self.cursor_pos > 0:
                        self.text_content = self.text_content[:self.cursor_pos-1] + self.text_content[self.cursor_pos:]
                        self.cursor_pos -= 1
                self._update_scroll()
            elif event.key == pygame.K_DELETE:
                if not self._delete_selection():
                    self.text_content = self.text_content[:self.cursor_pos] + self.text_content[self.cursor_pos+1:]
                self._update_scroll()
            
            # Handle return key for multiline
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.multiline:
                # insert newline at cursor
                self._delete_selection()
                self.text_content = (self.text_content[:self.cursor_pos] + '\n' +
                                     self.text_content[self.cursor_pos:])
                self.cursor_pos += 1
                self._update_scroll()
            # Handle cursor movement
            elif event.key == pygame.K_LEFT:
                if shift_pressed:
                    if self.selection_start is None:
                        self.selection_start = self.cursor_pos
                    self.cursor_pos = max(0, self.cursor_pos - 1)
                    self.selection_end = self.cursor_pos
                else:
                    if self.selection_start is not None:
                        # Jump to start of selection
                        self.cursor_pos = min(self.selection_start, self.selection_end)
                    else:
                        self.cursor_pos = max(0, self.cursor_pos - 1)
                    self.selection_start = None
                    self.selection_end = None
                self._update_scroll()
                    
            elif event.key == pygame.K_RIGHT:
                if shift_pressed:
                    if self.selection_start is None:
                        self.selection_start = self.cursor_pos
                    self.cursor_pos = min(len(self.text_content), self.cursor_pos + 1)
                    self.selection_end = self.cursor_pos
                else:
                    if self.selection_start is not None:
                        # Jump to end of selection
                        self.cursor_pos = max(self.selection_start, self.selection_end)
                    else:
                        self.cursor_pos = min(len(self.text_content), self.cursor_pos + 1)
                    self.selection_start = None
                    self.selection_end = None
                self._update_scroll()
                    
            elif event.key == pygame.K_UP and self.multiline:
                # move cursor to previous line at roughly same column
                lines = self.text_content.split('\n')
                # determine current line and column
                prefix = self.text_content[:self.cursor_pos]
                cur_line_idx = prefix.count('\n')
                cur_col = len(prefix.split('\n')[-1])
                if cur_line_idx > 0:
                    prev_line_len = len(lines[cur_line_idx - 1])
                    target_col = min(cur_col, prev_line_len)
                    # compute new cursor_pos
                    self.cursor_pos = sum(len(l) + 1 for l in lines[:cur_line_idx - 1]) + target_col
                self._update_scroll()
                    
            elif event.key == pygame.K_DOWN and self.multiline:
                lines = self.text_content.split('\n')
                prefix = self.text_content[:self.cursor_pos]
                cur_line_idx = prefix.count('\n')
                cur_col = len(prefix.split('\n')[-1])
                if cur_line_idx < len(lines) - 1:
                    next_line_len = len(lines[cur_line_idx + 1])
                    target_col = min(cur_col, next_line_len)
                    self.cursor_pos = sum(len(l) + 1 for l in lines[:cur_line_idx + 1]) + target_col
                self._update_scroll()
                    
            elif event.key == pygame.K_HOME:
                if shift_pressed:
                    if self.selection_start is None:
                        self.selection_start = self.cursor_pos
                    self.cursor_pos = 0
                    self.selection_end = self.cursor_pos
                else:
                    self.cursor_pos = 0
                    self.selection_start = None
                    self.selection_end = None
                self._update_scroll()
                    
            elif event.key == pygame.K_END:
                if shift_pressed:
                    if self.selection_start is None:
                        self.selection_start = self.cursor_pos
                    self.cursor_pos = len(self.text_content)
                    self.selection_end = self.cursor_pos
                else:
                    self.cursor_pos = len(self.text_content)
                    self.selection_start = None
                    self.selection_end = None
                self._update_scroll()
            
            # Handle regular text input
            else:
                # Don't process text if Ctrl or Alt is held (except Ctrl+V which is handled above)
                if not (ctrl_pressed or (event.mod & pygame.KMOD_ALT)):
                    # Filter out modifier keys and other non-printable keys
                    if (event.unicode.isprintable() and 
                        (self.max_length is None or len(self.text_content) < self.max_length) and
                        event.key not in (pygame.K_LSHIFT, pygame.K_RSHIFT, 
                                         pygame.K_LCTRL, pygame.K_RCTRL,
                                         pygame.K_LALT, pygame.K_RALT,
                                         pygame.K_CAPSLOCK, pygame.K_NUMLOCK,
                                         pygame.K_SCROLLOCK, pygame.K_TAB,
                                         pygame.K_ESCAPE, pygame.K_RETURN,
                                         pygame.K_KP_ENTER)):
                        # Delete selection first if any
                        self._delete_selection()
                        
                        self.text_content = (self.text_content[:self.cursor_pos] + 
                                            event.unicode + 
                                            self.text_content[self.cursor_pos:])
                        self.cursor_pos += 1
                        self._update_scroll()
    
    def update(self, delta_time: float):
        """Update cursor blink animation."""
        self.cursor_blink_timer += delta_time
        if self.cursor_blink_timer >= self.cursor_blink_speed:
            self.cursor_visible = not self.cursor_visible
            self.cursor_blink_timer = 0
        
        # Reset cursor blink when typing or moving cursor
        if self.is_focused:
            self.cursor_visible = True
    
    def get_text(self) -> str:
        """Get the input text."""
        return self.text_content
    
    def set_text(self, text: str):
        """Set the input text."""
        if self.max_length is None:
            self.text_content = text
        else:
            self.text_content = text[:self.max_length]
        self.cursor_pos = len(self.text_content)
        self.selection_start = None
        self.selection_end = None
        self._update_scroll()
    
    def clear(self):
        """Clear the input."""
        self.text_content = ''
        self.cursor_pos = 0
        self.selection_start = None
        self.selection_end = None
        self.scroll_offset = 0
    
    def draw(self):
        """Draw text input field."""
        surface = self.get_surface()
        if not surface:
            return
        
        draw_pos = self.get_draw_position()
        dx, dy = int(draw_pos[0]), int(draw_pos[1])

        # Draw background
        bg_rect = pygame.Rect(dx, dy, self.rect.width, self.rect.height)
        pygame.draw.rect(surface, self.background_color, bg_rect)

        # Border color indicates focus
        b_color = (0, 120, 215) if self.is_focused else self.border_color
        b_thickness = self.border_thickness + (1 if self.is_focused else 0)
        pygame.draw.rect(surface, b_color, bg_rect, b_thickness)

        # Prepare font
        font = pygame.font.SysFont(self.font_name, self.font_size)
        display_text = self.text_content if self.text_content else self.placeholder

        # Compute background luminance for contrast
        r, g, b = self.background_color
        luminance = 0.299 * r + 0.587 * g + 0.114 * b
        is_dark_bg = luminance < 128

        if self.text_content:
            text_color = self.font_color if not is_dark_bg else (255, 255, 255)
        else:
            text_color = (180, 180, 180) if not is_dark_bg else (200, 200, 200)

        # If input is not focused, use white (or near-white) text per user preference
        if not self.is_focused:
            text_color = (255, 255, 255) if self.text_content else (230, 230, 230)

        # Ensure padding is an int (it's stored as tuple: top, right, bottom, left)
        left_padding = self.padding[3] if isinstance(self.padding, tuple) else self.padding
        text_x = dx + left_padding
        text_y = dy + (self.rect.height - font.get_height()) // 2

        # Create a clipping rectangle for text area
        # Ensure padding values are ints (padding tuple: top, right, bottom, left)
        left_pad = self.padding[3] if isinstance(self.padding, tuple) else self.padding
        right_pad = self.padding[1] if isinstance(self.padding, tuple) else self.padding
        text_area_rect = pygame.Rect(dx + left_pad, dy, 
                                     self.rect.width - left_pad - right_pad, 
                                     self.rect.height)
        
        # Save the current clip area and set new one
        original_clip = surface.get_clip()
        surface.set_clip(text_area_rect)

        # Draw selection highlight (single-line only)
        if (not self.multiline and self.is_focused and self.selection_start is not None and 
            self.selection_end is not None and self.selection_start != self.selection_end):
            start = min(self.selection_start, self.selection_end)
            end = max(self.selection_start, self.selection_end)
            start_x = text_x + font.size(self.text_content[:start])[0] - self.scroll_offset
            end_x = text_x + font.size(self.text_content[:end])[0] - self.scroll_offset
            selection_rect = pygame.Rect(start_x, text_y, end_x - start_x, font.get_height())
            pygame.draw.rect(surface, self.selection_color, selection_rect)

        # Draw text (shifted by scroll offset). handle multiline
        if not self.multiline:
            text_surf = font.render(display_text, True, text_color)
            surface.blit(text_surf, (text_x - self.scroll_offset, text_y))
        else:
            lines = self.text_content.split('\n') if self.text_content else ['']
            for idx, line in enumerate(lines):
                y = text_y + idx * font.get_height() - self.scroll_offset_y
                if y + font.get_height() < dy:
                    continue
                if y > dy + self.rect.height:
                    break
                text_surf = font.render(line, True, text_color)
                surface.blit(text_surf, (text_x - self.scroll_offset, y))

        # Draw cursor
        if self.is_focused and self.cursor_visible:
            if not self.multiline:
                cursor_x = text_x + font.size(self.text_content[:self.cursor_pos])[0] - self.scroll_offset
                cursor_y = text_y
            else:
                # determine line/column for cursor
                prefix = self.text_content[:self.cursor_pos]
                line_idx = prefix.count('\n')
                col = len(prefix.split('\n')[-1])
                cursor_x = text_x + font.size((self.text_content.split('\n')[line_idx])[:col])[0] - self.scroll_offset
                cursor_y = text_y + line_idx * font.get_height() - self.scroll_offset_y
            pygame.draw.line(surface, self.cursor_color,
                             (int(cursor_x), int(cursor_y)),
                             (int(cursor_x), int(cursor_y + font.get_height())),
                             self.cursor_width)
        
        # Restore original clip area
        surface.set_clip(original_clip)



class Checkbox(Object):
    """Checkbox UI element with checked/unchecked state."""
    
    def __init__(self, parent_container: Union[pygame.Surface, Frame], x: int, y: int,
                 width: int, height: int, label: str = "", **kwargs):
        super().__init__(parent_container, x, y, width, height, **kwargs)
        self.label = label
        self.checked = kwargs.get('checked', False)
        self.on_change = kwargs.get('on_change', None)
        self.box_size = kwargs.get('box_size', min(width, height) - 4)
        self.background_color = kwargs.get('color', (255, 255, 255))
        self.border_color = kwargs.get('border_color', (0, 0, 0))
        self.check_color = kwargs.get('check_color', (0, 150, 0))
        self.font_size = kwargs.get('font_size', 16)
        self.font_name = kwargs.get('font_name', 'Arial')
        self.font_color = kwargs.get('font_color', (0, 0, 0))
        
        # Auto-register as child if parent is a Frame
        if isinstance(self.parent_container, Frame):
            self.parent_container.add_child(self)
    
    def handle_event(self, event: pygame.event.EventType):
        """Handle click events."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.checked = not self.checked
                if self.on_change:
                    self.on_change(self.checked)
    
    def is_checked(self) -> bool:
        """Get checkbox state."""
        return self.checked
    
    def set_checked(self, checked: bool):
        """Set checkbox state."""
        self.checked = checked
    
    def draw(self):
        """Draw checkbox."""
        try:
            surface = self.get_surface()
            if not surface:
                return
            
            draw_pos = self.get_draw_position()
            # Ensure draw_pos is integers
            draw_pos = (int(draw_pos[0]), int(draw_pos[1]))
            
            # Draw checkbox box
            box_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.box_size, self.box_size)
            pygame.draw.rect(surface, self.background_color, box_rect)
            pygame.draw.rect(surface, self.border_color, box_rect, 2)
            
            # Draw checkmark if checked
            if self.checked:
                # Simple checkmark
                check_points = [
                    (int(draw_pos[0] + self.box_size * 0.25), int(draw_pos[1] + self.box_size * 0.5)),
                    (int(draw_pos[0] + self.box_size * 0.4), int(draw_pos[1] + self.box_size * 0.65)),
                    (int(draw_pos[0] + self.box_size * 0.75), int(draw_pos[1] + self.box_size * 0.3))
                ]
                pygame.draw.lines(surface, self.check_color, False, check_points, 3)
            
            # Draw label
            if self.label:
                font = pygame.font.SysFont(self.font_name, self.font_size)
                label_surf = font.render(self.label, True, self.font_color)
                label_rect = label_surf.get_rect(topleft=(draw_pos[0] + self.box_size + 10, 
                                                          draw_pos[1] + (self.box_size - label_surf.get_height()) // 2))
                surface.blit(label_surf, label_rect)
        except Exception as e:
            print(f"[WARNING] Error drawing Checkbox: {e}")
            import traceback
            traceback.print_exc()


class Slider(Object):
    """Slider UI element for selecting values in a range."""
    
    def __init__(self, parent_container: Union[pygame.Surface, Frame], x: int, y: int,
                 width: int, height: int, **kwargs):
        super().__init__(parent_container, x, y, width, height, **kwargs)
        self.min_value = kwargs.get('min_value', 0)
        self.max_value = kwargs.get('max_value', 100)
        self.current_value = kwargs.get('current_value', self.min_value)
        self.on_change = kwargs.get('on_change', None)
        self.track_height = kwargs.get('track_height', 6)
        self.thumb_size = kwargs.get('thumb_size', 20)
        self.track_color = kwargs.get('track_color', (200, 200, 200))
        self.thumb_color = kwargs.get('thumb_color', (100, 100, 255))
        self.fill_color = kwargs.get('fill_color', (0, 150, 255))
        self.is_dragging = False
        
        # Auto-register as child if parent is a Frame
        if isinstance(self.parent_container, Frame):
            self.parent_container.add_child(self)
    
    def handle_event(self, event: pygame.event.EventType):
        """Handle slider interaction."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            thumb_rect = self._get_thumb_rect()
            if thumb_rect.collidepoint(event.pos):
                self.is_dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.is_dragging = False
        elif event.type == pygame.MOUSEMOTION and self.is_dragging:
            self._update_value_from_mouse(event.pos)
    
    def _get_thumb_rect(self) -> pygame.Rect:
        """Get the thumb button rectangle."""
        draw_pos = self.get_draw_position()
        track_width = self.rect.width - self.thumb_size
        position_ratio = (self.current_value - self.min_value) / (self.max_value - self.min_value)
        thumb_x = draw_pos[0] + position_ratio * track_width
        thumb_y = draw_pos[1] + (self.rect.height - self.thumb_size) // 2
        return pygame.Rect(thumb_x, thumb_y, self.thumb_size, self.thumb_size)
    
    def _update_value_from_mouse(self, mouse_pos: Tuple[int, int]):
        """Update slider value based on mouse position."""
        draw_pos = self.get_draw_position()
        track_width = self.rect.width - self.thumb_size
        relative_x = max(0, min(mouse_pos[0] - draw_pos[0], track_width))
        position_ratio = relative_x / track_width
        new_value = self.min_value + position_ratio * (self.max_value - self.min_value)
        self.current_value = new_value
        if self.on_change:
            self.on_change(self.current_value)
    
    def get_value(self) -> float:
        """Get current slider value."""
        return self.current_value
    
    def set_value(self, value: float):
        """Set slider value."""
        self.current_value = max(self.min_value, min(self.max_value, value))
    
    def draw(self):
        """Draw slider."""
        surface = self.get_surface()
        if not surface:
            return
        
        draw_pos = self.get_draw_position()
        
        # Draw track
        track_rect = pygame.Rect(draw_pos[0], 
                                 draw_pos[1] + (self.rect.height - self.track_height) // 2,
                                 self.rect.width, self.track_height)
        pygame.draw.rect(surface, self.track_color, track_rect)
        
        # Draw fill
        position_ratio = (self.current_value - self.min_value) / (self.max_value - self.min_value)
        fill_width = self.rect.width * position_ratio
        fill_rect = pygame.Rect(draw_pos[0], 
                               draw_pos[1] + (self.rect.height - self.track_height) // 2,
                               fill_width, self.track_height)
        pygame.draw.rect(surface, self.fill_color, fill_rect)
        
        # Draw thumb
        thumb_rect = self._get_thumb_rect()
        pygame.draw.circle(surface, self.thumb_color, thumb_rect.center, self.thumb_size // 2)


class ProgressBar(Object):
    """Progress bar UI element."""
    
    def __init__(self, parent_container: Union[pygame.Surface, Frame], x: int, y: int,
                 width: int, height: int, **kwargs):
        super().__init__(parent_container, x, y, width, height, **kwargs)
        self.min_value = kwargs.get('min_value', 0)
        self.max_value = kwargs.get('max_value', 100)
        self.current_value = kwargs.get('current_value', self.min_value)
        self.background_color = kwargs.get('background_color', (0, 0, 0))
        self.fill_color = kwargs.get('fill_color', (0, 200, 0))
        self.border_color = kwargs.get('border_color', (0, 0, 0))
        self.border_thickness = kwargs.get('border_thickness', 1)
        self.padding = kwargs.get('padding', 4)
        self.inner_color = kwargs.get('inner_color', (30, 30, 30))
        self.show_text = kwargs.get('show_text', True)
        self.font_size = kwargs.get('font_size', 12)
        self.font_name = kwargs.get('font_name', 'Arial')
        self.font_color = kwargs.get('font_color', (0, 0, 0))
        
        # Auto-register as child if parent is a Frame
        if isinstance(self.parent_container, Frame):
            self.parent_container.add_child(self)
    
    def set_value(self, value: float):
        """Set progress value."""
        self.current_value = max(self.min_value, min(self.max_value, value))
    
    def get_value(self) -> float:
        """Get current progress value."""
        return self.current_value
    
    def get_percentage(self) -> float:
        """Get progress as percentage (0-100)."""
        return ((self.current_value - self.min_value) / (self.max_value - self.min_value)) * 100
    
    def draw(self):
        """Draw progress bar."""
        surface = self.get_surface()
        if not surface:
            return
        
        draw_pos = self.get_draw_position()
        
        # Draw background
        bg_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
        pygame.draw.rect(surface, self.background_color, bg_rect)
        # Draw inset inner bar (provides visible track) and the green fill inside it
        # Ensure padding is an int (it could be tuple: top, right, bottom, left)
        pad_val = self.padding if isinstance(self.padding, int) else self.padding[0]
        inner_rect = pygame.Rect(
            draw_pos[0] + pad_val,
            draw_pos[1] + pad_val,
            max(0, self.rect.width - 2 * pad_val),
            max(0, self.rect.height - 2 * pad_val)
        )
        pygame.draw.rect(surface, self.inner_color, inner_rect)

        # Draw fill inside inner_rect
        progress_ratio = 0.0 if self.max_value == self.min_value else (self.current_value - self.min_value) / (self.max_value - self.min_value)
        fill_width = max(0, min(inner_rect.width, int(inner_rect.width * progress_ratio)))
        if fill_width > 0:
            fill_rect = pygame.Rect(inner_rect.x, inner_rect.y, fill_width, inner_rect.height)
            pygame.draw.rect(surface, self.fill_color, fill_rect)
        
        # Draw border
        pygame.draw.rect(surface, self.border_color, bg_rect, self.border_thickness)
        
        # Draw text
        if self.show_text:
            percentage = self.get_percentage()
            # choose a readable text color on top of the inner bar
            r, g, b = self.inner_color
            luminance = 0.299 * r + 0.587 * g + 0.114 * b
            perc_color = self.font_color if luminance > 128 else (255, 255, 255)
            font = pygame.font.SysFont(self.font_name, self.font_size)
            text_surf = font.render(f"{percentage:.0f}%", True, perc_color)
            text_rect = text_surf.get_rect(center=bg_rect.center)
            surface.blit(text_surf, text_rect)


class Image(Object):
    """Image display element."""
    
    def __init__(self, parent_container: Union[pygame.Surface, Frame], x: int, y: int,
                 width: int, height: int, image_path: str = None, **kwargs):
        super().__init__(parent_container, x, y, width, height, **kwargs)
        self.image_path = image_path
        self.image = None
        self.scaled_image = None
        self.keep_aspect_ratio = kwargs.get('keep_aspect_ratio', True)
        
        if image_path:
            try:
                self.image = pygame.image.load(image_path)
                self._scale_image()
            except pygame.error as e:
                print(f"Could not load image '{image_path}': {e}")
        
        # Auto-register as child if parent is a Frame
        if isinstance(self.parent_container, Frame):
            self.parent_container.add_child(self)
    
    def _scale_image(self):
        """Scale image to fit the rectangle."""
        if not self.image:
            return
        
        if self.keep_aspect_ratio:
            self.image.fit(pygame.Rect(0, 0, self.rect.width, self.rect.height))
        self.scaled_image = pygame.transform.scale(self.image, (self.rect.width, self.rect.height))
    
    def set_image(self, image_path: str):
        """Load and set a new image."""
        try:
            self.image = pygame.image.load(image_path)
            self.image_path = image_path
            self._scale_image()
        except pygame.error as e:
            print(f"Could not load image '{image_path}': {e}")
    
    def draw(self):
        """Draw image."""
        if not self.scaled_image:
            return
        
        surface = self.get_surface()
        if not surface:
            return
        
        draw_pos = self.get_draw_position()
        surface.blit(self.scaled_image, (draw_pos[0], draw_pos[1]))


class Label(Object):
    """Label UI element for displaying static text."""
    
    def __init__(self, parent_container: Union[pygame.Surface, Frame], x: int, y: int,
                 width: int, height: int, text: str = "", **kwargs):
        super().__init__(parent_container, x, y, width, height, **kwargs)
        self.text_content = text
        self.font_size = kwargs.get('font_size', 14)
        self.font_name = kwargs.get('font_name', 'Arial')
        self.font_color = kwargs.get('font_color', (0, 0, 0))
        self.font_bold = kwargs.get('font_bold', False)
        self.font_italic = kwargs.get('font_italic', False)
        self.alignment = kwargs.get('alignment', 'left')  # left, center, right
        self.background_color = kwargs.get('background_color', None)
        self.padding = kwargs.get('padding', 5)
        
        # Auto-register as child if parent is a Frame
        if isinstance(self.parent_container, Frame):
            self.parent_container.add_child(self)
    
    def set_text(self, text: str):
        """Set the label text."""
        self.text_content = text
    
    def get_text(self) -> str:
        """Get the label text."""
        return self.text_content
    
    def draw(self):
        """Draw label."""
        surface = self.get_surface()
        if not surface:
            return
        
        draw_pos = self.get_draw_position()
        
        # Draw background if specified
        if self.background_color:
            bg_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
            pygame.draw.rect(surface, self.background_color, bg_rect)
        
        # Draw text
        font = pygame.font.SysFont(self.font_name, self.font_size, self.font_bold, self.font_italic)
        text_surf = font.render(self.text_content, True, self.font_color)
        
        if self.alignment == 'center':
            text_rect = text_surf.get_rect(center=(draw_pos[0] + self.rect.width // 2,
                                                   draw_pos[1] + self.rect.height // 2))
        elif self.alignment == 'right':
            text_rect = text_surf.get_rect(topright=(draw_pos[0] + self.rect.width - self.padding,
                                                     draw_pos[1] + self.padding))
        else:  # left
            text_rect = text_surf.get_rect(topleft=(draw_pos[0] + self.padding,
                                                    draw_pos[1] + self.padding))
        
        surface.blit(text_surf, text_rect)


from typing import Union, Callable
import pygame

class Button(Object):
    """Button UI element with hover and click states."""
    
    def __init__(self, parent_container: Union[pygame.Surface, 'Frame'], x: int, y: int,
                 width: int, height: int, label: str = "Button", **kwargs):
        # Store button-specific properties before calling super().__init__
        self.label = label
        self.on_click: Callable = kwargs.get('on_click', None)
        self.is_hovered: bool = False
        self.is_pressed: bool = False
        self.on_pressed: bool = False  # True only at the moment of press
        self._reset_on_pressed: bool = False  # Internal flag to reset on_pressed next frame
        
        # Button color states
        self.normal_color = kwargs.get('color', (100, 100, 100))
        self.hover_color = kwargs.get('hover_color', (150, 150, 150))
        self.press_color = kwargs.get('press_color', (50, 50, 50))
        self.disabled_color = kwargs.get('disabled_color', (60, 60, 60))
        self.current_color = self.normal_color
        
        # Override text property with label
        kwargs['text'] = label
        
        # Call parent constructor
        super().__init__(parent_container, x, y, width, height, **kwargs)
        
        # Update current color to background color
        self.current_color = self.background_color
    
    def handle_event(self, event: pygame.event.EventType):
        """Handle button events."""
        if not self.enabled or not self.visible:
            return
        
        # Get absolute position for collision detection
        abs_rect = self.get_absolute_rect()
        
        if event.type == pygame.MOUSEMOTION:
            if abs_rect.collidepoint(event.pos):
                self.is_hovered = True
                self.current_color = self.hover_color
            else:
                self.is_hovered = False
                self.current_color = self.normal_color
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left mouse button
                if self.is_hovered:
                    self.is_pressed = True
                    self.on_pressed = True  # Set to True at the moment of press
                    self._reset_on_pressed = True  # Schedule reset for next update
                    self.current_color = self.press_color
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Left mouse button
                if self.is_pressed and self.is_hovered:
                    if self.on_click:
                        self.on_click()
                self.is_pressed = False
                self.current_color = self.hover_color if self.is_hovered else self.normal_color
    
    def draw(self):
        """Draw button with border radius support."""
        if not self.visible:
            return
        
        surface = self.get_surface()
        if not surface:
            print("[WARNING] Parent container must be drawable.")
            return
        
        draw_pos = self.get_draw_position()
        draw_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
        
        # Use disabled color if button is disabled
        display_color = self.disabled_color if not self.enabled else self.current_color
        
        # Draw shadow if enabled
        if self.shadow:
            shadow_rect = draw_rect.copy()
            shadow_rect.x += self.shadow_offset[0]
            shadow_rect.y += self.shadow_offset[1]
            if self.border_radius > 0:
                pygame.draw.rect(surface, self.shadow_color, shadow_rect, 
                               border_radius=self.border_radius)
            else:
                pygame.draw.rect(surface, self.shadow_color, shadow_rect)
        
        # Draw button background with border radius
        if self.opacity < 255:
            # Create temporary surface with alpha
            temp_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            bg_color = (*display_color, self.opacity)
            if self.border_radius > 0:
                pygame.draw.rect(temp_surface, bg_color, temp_surface.get_rect(), 
                               border_radius=self.border_radius)
            else:
                pygame.draw.rect(temp_surface, bg_color, temp_surface.get_rect())
            surface.blit(temp_surface, draw_pos)
        else:
            if self.border_radius > 0:
                pygame.draw.rect(surface, display_color, draw_rect, 
                               border_radius=self.border_radius)
            else:
                pygame.draw.rect(surface, display_color, draw_rect)
        
        # Draw border
        if self.border_thickness > 0:
            if self.respective_border:
                # Border grows outward
                border_rect = pygame.Rect(
                    draw_rect.x - self.border_thickness,
                    draw_rect.y - self.border_thickness,
                    draw_rect.width + 2 * self.border_thickness,
                    draw_rect.height + 2 * self.border_thickness
                )
                if self.border_radius > 0:
                    pygame.draw.rect(surface, self.border_color, border_rect, 
                                   self.border_thickness, border_radius=self.border_radius)
                else:
                    pygame.draw.rect(surface, self.border_color, border_rect, 
                                   self.border_thickness)
            else:
                # Border grows inward
                if self.border_radius > 0:
                    pygame.draw.rect(surface, self.border_color, draw_rect, 
                                   self.border_thickness, border_radius=self.border_radius)
                else:
                    pygame.draw.rect(surface, self.border_color, draw_rect, 
                                   self.border_thickness)
        
        # Draw label text
        if self.label:
            label_surf = self.font.render(self.label, True, self.font_color)
            label_rect = label_surf.get_rect()
            
            # Apply text alignment
            if self.text_align == 'center':
                label_rect.center = draw_rect.center
            elif self.text_align == 'right':
                label_rect.midright = draw_rect.midright
                label_rect.x -= self.padding[1]  # right padding
            else:  # left
                label_rect.midleft = draw_rect.midleft
                label_rect.x += self.padding[3]  # left padding
            
            surface.blit(label_surf, label_rect)
        
        # Draw all children (sorted by z-index)
        sorted_children = sorted(self.children, key=lambda c: getattr(c, 'z_index', 0))
        for child in sorted_children:
            child.draw()
    
    def update(self, delta_time: float):
        """Update button and its children."""
        if not self.enabled:
            self.current_color = self.disabled_color
        
        # Reset on_pressed after one frame
        if self._reset_on_pressed:
            self.on_pressed = False
            self._reset_on_pressed = False
        
        # Call parent update for children
        super().update(delta_time)
    
    def set_label(self, label: str):
        """Update button label."""
        self.label = label
        self.text = label
    
    def set_enabled(self, enabled: bool):
        """Enable or disable the button."""
        self.enabled = enabled
        if not enabled:
            self.is_hovered = False
            self.is_pressed = False
            self.current_color = self.disabled_color
        else:
            self.current_color = self.normal_color

class Dropdown(Object):
    """Dropdown/Select UI element."""
    
    def __init__(self, parent_container: Union[pygame.Surface, Frame], x: int, y: int,
                 width: int, height: int, options: List[str] = None, **kwargs):
        super().__init__(parent_container, x, y, width, height, **kwargs)
        self.options = options or []
        self.selected_index = kwargs.get('selected_index', 0)
        self.on_select = kwargs.get('on_select', None)
        self.is_open = False
        self.dropdown_height = kwargs.get('dropdown_height', 150)
        self.background_color = kwargs.get('color', (255, 255, 255))
        self.hover_color = kwargs.get('hover_color', (200, 200, 255))
        self.border_color = kwargs.get('border_color', (0, 0, 0))
        self.border_thickness = kwargs.get('border_thickness', 1)
        self.font_size = kwargs.get('font_size', 14)
        self.font_name = kwargs.get('font_name', 'Arial')
        self.font_color = kwargs.get('font_color', (0, 0, 0))
        self.option_height = kwargs.get('option_height', height)
        
        # Auto-register as child if parent is a Frame
        if isinstance(self.parent_container, Frame):
            self.parent_container.add_child(self)
    
    def handle_event(self, event: pygame.event.EventType):
        """Handle dropdown events."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            draw_pos = self.get_draw_position()
            main_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
            
            if main_rect.collidepoint(event.pos):
                self.is_open = not self.is_open
            elif self.is_open:
                # Check if click is on an option
                for i, option in enumerate(self.options):
                    option_rect = pygame.Rect(draw_pos[0], 
                                             draw_pos[1] + self.rect.height + (i * self.option_height),
                                             self.rect.width, self.option_height)
                    if option_rect.collidepoint(event.pos):
                        self.selected_index = i
                        self.is_open = False
                        if self.on_select:
                            self.on_select(self.get_selected())
                        break
    
    def get_selected(self) -> str:
        """Get selected option."""
        if 0 <= self.selected_index < len(self.options):
            return self.options[self.selected_index]
        return ""
    
    def set_options(self, options: List[str]):
        """Set dropdown options."""
        self.options = options
        self.selected_index = max(0, min(self.selected_index, len(options) - 1))
    
    def set_selected(self, index: int):
        """Set selected option by index."""
        if 0 <= index < len(self.options):
            self.selected_index = index
    
    def draw(self):
        """Draw dropdown."""
        surface = self.get_surface()
        if not surface:
            return
        
        draw_pos = self.get_draw_position()
        main_rect = pygame.Rect(draw_pos[0], draw_pos[1], self.rect.width, self.rect.height)
        
        # Draw main button
        pygame.draw.rect(surface, self.background_color, main_rect)
        pygame.draw.rect(surface, self.border_color, main_rect, self.border_thickness)
        
        # Draw selected text
        if self.options:
            font = pygame.font.SysFont(self.font_name, self.font_size)
            text_surf = font.render(self.get_selected(), True, self.font_color)
            text_rect = text_surf.get_rect(topleft=(draw_pos[0] + 5, main_rect.centery - text_surf.get_height() // 2))
            surface.blit(text_surf, text_rect)
        
        # Draw dropdown arrow
        arrow_points = [
            (draw_pos[0] + self.rect.width - 15, draw_pos[1] + self.rect.height // 2 - 5),
            (draw_pos[0] + self.rect.width - 5, draw_pos[1] + self.rect.height // 2 - 5),
            (draw_pos[0] + self.rect.width - 10, draw_pos[1] + self.rect.height // 2 + 5)
        ]
        pygame.draw.polygon(surface, self.border_color, arrow_points)
        
        # Draw options if open
        if self.is_open:
            for i, option in enumerate(self.options):
                option_rect = pygame.Rect(draw_pos[0], 
                                         draw_pos[1] + self.rect.height + (i * self.option_height),
                                         self.rect.width, self.option_height)
                
                # Highlight selected option
                color = self.hover_color if i == self.selected_index else self.background_color
                pygame.draw.rect(surface, color, option_rect)
                pygame.draw.rect(surface, self.border_color, option_rect, self.border_thickness)
                
                # Draw option text
                font = pygame.font.SysFont(self.font_name, self.font_size)
                text_surf = font.render(option, True, self.font_color)
                text_rect = text_surf.get_rect(topleft=(draw_pos[0] + 5, option_rect.centery - text_surf.get_height() // 2))
                surface.blit(text_surf, text_rect)




class UIManager:
    """Manages multiple UI elements and handles events."""

    def __init__(self):
        self.ui_elements: List = []
        self.root_surface: Optional[pygame.Surface] = None
        self.id_counter: int = 0
        self.id_map: dict = {}  # Maps IDs to elements
        self.original_layout: dict = {}  # Stores original positions/sizes for reorganize
        self.original_window_size: Optional[Tuple[int, int]] = None
        self.current_window_size: Optional[Tuple[int, int]] = None

    def set_screen(self, surface: pygame.Surface):
        """Set the root surface where top-level elements may draw."""
        self.root_surface = surface
        if self.root_surface:
            self.current_window_size = (surface.get_width(), surface.get_height())
            if not self.original_window_size:
                self.original_window_size = self.current_window_size

    def add_element(self, element) -> object:
        """Add a UI element. Auto-generates ID if not provided, prevents duplicates."""
        # Generate or validate ID
        if not hasattr(element, 'id') or element.id is None:
            element.id = f"element_{self.id_counter}"
            self.id_counter += 1
        else:
            # Check for duplicates
            if element.id in self.id_map:
                print(f"[WARNING] Duplicate ID '{element.id}' detected. Renaming to '{element.id}_dup_{self.id_counter}'")
                element.id = f"{element.id}_dup_{self.id_counter}"
                self.id_counter += 1
        
        self.ui_elements.append(element)
        self.id_map[element.id] = element
        
        # Store original layout for reorganize
        if hasattr(element, 'rect'):
            self.original_layout[element.id] = {
                'x': element.rect.x,
                'y': element.rect.y,
                'width': element.rect.width,
                'height': element.rect.height
            }
        
        return element

    def remove_element(self, element):
        """Remove a UI element."""
        if element in self.ui_elements:
            self.ui_elements.remove(element)
            if hasattr(element, 'id') and element.id in self.id_map:
                del self.id_map[element.id]
                if element.id in self.original_layout:
                    del self.original_layout[element.id]

    def _resolve_element(self, element_ref: Union[str, object]) -> Optional[object]:
        """Resolve element reference (ID string or Object instance)."""
        if isinstance(element_ref, str):
            return self.id_map.get(element_ref)
        elif hasattr(element_ref, 'rect'):  # Basic check for UI element
            return element_ref
        return None

    def draw_individual(self, element_ref: Union[str, object]):
        """Draw a single element by ID or instance."""
        element = self._resolve_element(element_ref)
        if element and hasattr(element, 'draw'):
            element.draw()
        elif element is None:
            print(f"[ERROR] Element not found: {element_ref}")

    def edit_properties(self, element_ref: Union[str, object], properties: Union[dict, list, tuple]):
        """Edit element properties. Properties can be dict, single property tuple, or list of tuples.
        
        Examples:
            ui.edit_properties('my_button', {'color': (255, 0, 0), 'font_size': 16})
            ui.edit_properties(button_obj, [('color', (255, 0, 0)), ('font_size', 16)])
        """
        element = self._resolve_element(element_ref)
        if not element:
            print(f"[ERROR] Element not found: {element_ref}")
            return
        
        # Convert to dict if needed
        if isinstance(properties, (list, tuple)):
            if len(properties) == 2 and not isinstance(properties[0], (list, tuple)):
                # Single property tuple like ('color', (255, 0, 0))
                properties = {properties[0]: properties[1]}
            else:
                # List of tuples
                properties = dict(properties)
        elif not isinstance(properties, dict):
            print(f"[ERROR] Properties must be dict, list of tuples, or tuple")
            return
        
        # Apply properties
        for key, value in properties.items():
            if hasattr(element, key):
                setattr(element, key, value)
            else:
                print(f"[WARNING] Element {element.id if hasattr(element, 'id') else 'unknown'} has no property '{key}'")

    def get_elements_by_type(self, element_type: type) -> List:
        """Get all elements of a specific type."""
        return [elem for elem in self.ui_elements if isinstance(elem, element_type)]

    def get_element_by_id(self, element_id: str) -> Optional[object]:
        """Get a UI element by its ID."""
        return self.id_map.get(element_id)

    def get_elements_by_id(self, element_id: str) -> List:
        """Get all UI elements with a specific ID."""
        return [elem for elem in self.ui_elements if hasattr(elem, 'id') and elem.id == element_id]

    def clear_elements(self):
        """Remove all UI elements."""
        self.ui_elements.clear()
        self.id_map.clear()
        self.original_layout.clear()

    def handle_events(self, events: List[pygame.event.Event]):
        """Handle events for all UI elements."""
        for event in events:
            for element in self.ui_elements:
                if hasattr(element, 'handle_event'):
                    element.handle_event(event)

    def update(self, delta_time: float):
        """Update all UI elements."""
        for element in self.ui_elements:
            if hasattr(element, 'update'):
                element.update(delta_time)

    def draw(self):
        """Draw all UI elements."""
        for element in self.ui_elements:
            if hasattr(element, 'draw'):
                element.draw()

    def reorganize(self, current_window_size: Tuple[int, int]):
        """Reorganize elements based on window size change (responsive design).
        
        Implements reflowing similar to search engines:
        - Scales elements proportionally
        - Reflows elements to fit new width
        - Maintains relative positions
        """
        if not self.original_window_size:
            self.original_window_size = current_window_size
            return
        
        self.current_window_size = current_window_size
        orig_w, orig_h = self.original_window_size
        curr_w, curr_h = current_window_size
        
        # Calculate scale factors
        scale_x = curr_w / orig_w if orig_w > 0 else 1
        scale_y = curr_h / orig_h if orig_h > 0 else 1
        
        # Sort elements by original position (top to bottom, left to right)
        sorted_elements = sorted(
            [e for e in self.ui_elements if hasattr(e, 'id') and e.id in self.original_layout],
            key=lambda e: (self.original_layout[e.id]['y'], self.original_layout[e.id]['x'])
        )
        
        # Group elements by rows using a tolerance-based approach
        rows = []
        row_tolerance = 20  # Elements within 20px vertically are considered same row
        
        for elem in sorted_elements:
            orig_layout = self.original_layout[elem.id]
            elem_y = orig_layout['y']
            
            # Find existing row or create new one
            found_row = False
            for row in rows:
                if row and abs(self.original_layout[row[0].id]['y'] - elem_y) <= row_tolerance:
                    row.append(elem)
                    found_row = True
                    break
            
            if not found_row:
                rows.append([elem])
        
        # Reflow elements row by row
        current_y = 0
        padding = 10
        
        for row_elements in rows:
            # Sort elements in row by X position
            row_elements.sort(key=lambda e: self.original_layout[e.id]['x'])
            
            max_height = 0
            current_x = 0
            
            for elem in row_elements:
                orig_layout = self.original_layout[elem.id]
                
                # Scale dimensions (ensure they're within valid range)
                new_width = max(1, min(2147483647, int(orig_layout['width'] * scale_x)))
                new_height = max(1, min(2147483647, int(orig_layout['height'] * scale_y)))
                
                # Check if element fits in current row
                if current_x + new_width > curr_w and current_x > 0:
                    # Move to next row
                    current_y += max_height + padding
                    current_x = 0
                    max_height = 0
                
                # Scale original position
                new_x = int(orig_layout['x'] * scale_x)
                new_y = int(orig_layout['y'] * scale_y)
                
                # Use scaled position, but apply reflow if needed
                if current_x > 0:  # Not first element in row
                    new_x = current_x
                    new_y = current_y
                else:  # First element in row
                    current_y = new_y
                
                # Set new position and size using pygame.Rect constructor
                elem.rect = pygame.Rect(new_x, new_y, new_width, new_height)
                
                current_x = new_x + new_width + padding
                max_height = max(max_height, new_height)

    def get_element_at(self, x: int, y: int) -> Optional[object]:
        """Get UI element at coordinates."""
        for element in reversed(self.ui_elements):  # Check from top to bottom
            if hasattr(element, 'rect') and element.rect.collidepoint(x, y):
                return element
        return None

    def reset_layout(self):
        """Reset all elements to their original positions and sizes."""
        for elem in self.ui_elements:
            if hasattr(elem, 'id') and elem.id in self.original_layout:
                orig = self.original_layout[elem.id]
                elem.rect = pygame.Rect(orig['x'], orig['y'], orig['width'], orig['height'])

class Motion:
    """Animation/Motion class for animating Object and Frame instances.
    
    Features:
    - Animate position (x, y)
    - Animate size (width, height)
    - Animate opacity and rotation
    - Multiple easing functions
    - Callback support for animation completion
    - Support for animating children along with parent
    - Looping animations
    
    Usage:
        motion = Motion(obj, target_x, target_y, duration)
        motion = Motion(obj, target_x=100, target_y=200, duration=2.0, easing='ease-out')
        motion.start()
        motion.update(delta_time)  # Call this in your game loop
    """
    
    # Easing function dictionary
    @staticmethod
    def _linear(t: float) -> float:
        """Linear interpolation: t = 0 to 1"""
        return t
    
    @staticmethod
    def _ease_in_quad(t: float) -> float:
        """Accelerating from zero velocity"""
        return t * t
    
    @staticmethod
    def _ease_out_quad(t: float) -> float:
        """Decelerating to zero velocity"""
        return t * (2 - t)
    
    @staticmethod
    def _ease_in_out_quad(t: float) -> float:
        """Acceleration until halfway, then deceleration"""
        return 2 * t * t if t < 0.5 else -1 + (4 - 2 * t) * t
    
    @staticmethod
    def _ease_in_cubic(t: float) -> float:
        """Accelerating from zero velocity (cubic)"""
        return t * t * t
    
    @staticmethod
    def _ease_out_cubic(t: float) -> float:
        """Decelerating to zero velocity (cubic)"""
        return 1 + (t - 1) ** 3
    
    @staticmethod
    def _ease_in_out_cubic(t: float) -> float:
        """Cubic acceleration/deceleration"""
        return 4 * t ** 3 if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2
    
    @staticmethod
    def _ease_in_sine(t: float) -> float:
        """Sine acceleration"""
        return 1 - ((t * 3.14159265359) / 2)
    
    @staticmethod
    def _ease_out_sine(t: float) -> float:
        """Sine deceleration"""
        return ((t * 3.14159265359) / 2)
    
    @staticmethod
    def _ease_in_out_sine(t: float) -> float:
        """Sine acceleration/deceleration"""
        return -(3.14159265359 * t - 3.14159265359) / 2
    
    @staticmethod
    def _ease_out_bounce(t: float) -> float:
        """Bounce effect"""
        if t < 1 / 2.75:
            return 7.5625 * t * t
        elif t < 2 / 2.75:
            t -= 1.5 / 2.75
            return 7.5625 * t * t + 0.75
        elif t < 2.5 / 2.75:
            t -= 2.25 / 2.75
            return 7.5625 * t * t + 0.9375
        else:
            t -= 2.625 / 2.75
            return 7.5625 * t * t + 0.984375
    
    @staticmethod
    def _ease_in_bounce(t: float) -> float:
        """Bounce ease-in"""
        return 1 - Motion._ease_out_bounce(1 - t)
    
    EASING_FUNCTIONS = {
        'linear': _linear.__func__,
        'ease-in': _ease_in_quad.__func__,
        'ease-out': _ease_out_quad.__func__,
        'ease-in-out': _ease_in_out_quad.__func__,
        'ease-in-cubic': _ease_in_cubic.__func__,
        'ease-out-cubic': _ease_out_cubic.__func__,
        'ease-in-out-cubic': _ease_in_out_cubic.__func__,
        'ease-in-sine': _ease_in_sine.__func__,
        'ease-out-sine': _ease_out_sine.__func__,
        'ease-in-out-sine': _ease_in_out_sine.__func__,
        'bounce': _ease_out_bounce.__func__,
        'bounce-in': _ease_in_bounce.__func__,
    }

    def __init__(self, instance: Union[Object, Frame, 'Entity'], *args, **kwargs) -> None:
        # allow Entity objects too (forward reference since Entity defined later)
        self.target = instance
        self.args = args
        self.kwargs = kwargs
        
        # Animation state
        self.is_running = False
        self.is_paused = False
        self.elapsed_time = 0.0
        self.start_values: dict = {}
        self.end_values: dict = {}
        
        # Default values
        self.duration = 1.0
        self.easing = 'linear'
        self.loop = False
        self.loop_count = 0
        self.reverse = False
        self.delay = 0.0
        self.on_complete = None
        self.on_update = None
        self.animate_children = True
        
        # Target properties (can be set via args or kwargs)
        self.target_x = None
        self.target_y = None
        self.target_width = None
        self.target_height = None
        self.target_opacity = None
        self.target_rotation = None
        
        self._handle_positional_args()
        self._handle_keyword_arguments()

    def _handle_keyword_arguments(self) -> None:
        """Process keyword arguments."""
        self.duration = self.kwargs.get('duration', self.kwargs.get('d', self.duration))
        self.easing = self.kwargs.get('easing', self.kwargs.get('e', self.easing))
        self.loop = self.kwargs.get('loop', False)
        self.reverse = self.kwargs.get('reverse', False)
        self.delay = self.kwargs.get('delay', 0.0)
        self.on_complete = self.kwargs.get('on_complete', None)
        self.on_update = self.kwargs.get('on_update', None)
        self.animate_children = self.kwargs.get('animate_children', True)
        
        # Target properties from kwargs
        self.target_x = self.kwargs.get('target_x', self.target_x)
        self.target_y = self.kwargs.get('target_y', self.target_y)
        self.target_width = self.kwargs.get('target_width', self.target_width)
        self.target_height = self.kwargs.get('target_height', self.target_height)
        self.target_opacity = self.kwargs.get('target_opacity', self.target_opacity)
        self.target_rotation = self.kwargs.get('target_rotation', self.target_rotation)

    def _handle_positional_args(self) -> None:
        """Process positional arguments: (target_x, target_y, duration, easing)."""
        if len(self.args) > 0 and isinstance(self.args[0], (int, float)):
            self.target_x = self.args[0]
        if len(self.args) > 1 and isinstance(self.args[1], (int, float)):
            self.target_y = self.args[1]
        if len(self.args) > 2 and isinstance(self.args[2], (int, float)):
            self.duration = self.args[2]
        if len(self.args) > 3 and isinstance(self.args[3], str):
            self.easing = self.args[3]

    def configure(self, **kwargs) -> None:
        """Configure animation properties (alias for config)."""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
            else:
                print(f"[WARNING] Motion has no attribute '{key}'")

    def config(self, **kwargs) -> None:
        """Configure animation properties."""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
            else:
                print(f"[WARNING] Motion has no attribute '{key}'")

    def start(self):
        """Start the animation."""
        if self.is_running:
            return
        
        # Store initial values
        self.start_values = {
            'x': self.target.x if hasattr(self.target, 'x') else self.target.rect.x,
            'y': self.target.y if hasattr(self.target, 'y') else self.target.rect.y,
            'width': self.target.width if hasattr(self.target, 'width') else self.target.rect.width,
            'height': self.target.height if hasattr(self.target, 'height') else self.target.rect.height,
            'opacity': getattr(self.target, 'opacity', 255),
            'rotation': getattr(self.target, 'rotation', 0),
        }
        
        # Set end values (only for properties that are being animated)
        self.end_values = {}
        if self.target_x is not None:
            self.end_values['x'] = self.target_x
        if self.target_y is not None:
            self.end_values['y'] = self.target_y
        if self.target_width is not None:
            self.end_values['width'] = self.target_width
        if self.target_height is not None:
            self.end_values['height'] = self.target_height
        if self.target_opacity is not None:
            self.end_values['opacity'] = self.target_opacity
        if self.target_rotation is not None:
            self.end_values['rotation'] = self.target_rotation
        
        self.is_running = True
        self.elapsed_time = 0.0

    def stop(self) -> None:
        """Stop the animation."""
        self.is_running = False

    def pause(self) -> None:
        """Pause the animation."""
        self.is_paused = True

    def resume(self) -> None:
        """Resume the paused animation."""
        self.is_paused = False

    def reset(self) -> None:
        """Reset animation to initial state."""
        self.elapsed_time = 0.0
        self.is_running = False
        self.is_paused = False
        # Restore initial values
        for key, value in self.start_values.items():
            self._set_target_property(key, value)

    def update(self, delta_time: float) -> bool:
        """Update animation progress. Returns True if animation is complete.
        
        Args:
            delta_time: Time elapsed since last update (in seconds)
            
        Returns:
            True if animation has completed, False otherwise
        """
        if not self.is_running or self.is_paused or not self.end_values:
            return False
        
        self.elapsed_time += delta_time
        
        # Handle delay
        if self.elapsed_time < self.delay:
            return False
        
        elapsed_anim = self.elapsed_time - self.delay
        progress = min(1.0, elapsed_anim / self.duration) if self.duration > 0 else 1.0
        
        # Apply easing function
        easing_func = self.EASING_FUNCTIONS.get(self.easing, self.EASING_FUNCTIONS['linear'])
        eased_progress = easing_func(progress)
        
        # If reverse is enabled and we're returning, invert progress
        if self.reverse and elapsed_anim / self.duration > 1.0:
            eased_progress = 1.0 - eased_progress
        
        # Interpolate and apply values
        for key, end_value in self.end_values.items():
            start_value = self.start_values.get(key, 0)
            current_value = start_value + (end_value - start_value) * eased_progress
            self._set_target_property(key, current_value)
        
        # Call on_update callback
        if self.on_update:
            self.on_update(progress)
        
        # Check if animation is complete
        if progress >= 1.0:
            if self.loop:
                self.loop_count += 1
                self.elapsed_time = 0.0
                self.start()
                return False
            else:
                self.is_running = False
                if self.on_complete:
                    self.on_complete()
                return True
        
        return False

    def _set_target_property(self, key: str, value: float) -> None:
        """Set a property on the target object."""
        if hasattr(self.target, key):
            setattr(self.target, key, value)
        else:
            # For rect-based objects
            if hasattr(self.target, 'rect'):
                if key in ('x', 'y'):
                    setattr(self.target.rect, key, int(value))
                elif key in ('width', 'height'):
                    if key == 'width':
                        self.target.rect.width = max(1, int(value))
                    else:
                        self.target.rect.height = max(1, int(value))

    def is_complete(self) -> bool:
        """Check if animation is complete."""
        return not self.is_running

    def get_progress(self) -> float:
        """Get animation progress (0.0 to 1.0)."""
        if self.duration <= 0:
            return 1.0
        elapsed_anim = max(0, self.elapsed_time - self.delay)
        return min(1.0, elapsed_anim / self.duration)

    def set_easing(self, easing: str) -> 'Motion':
        """Set easing function and return self for chaining.
        
        Valid values: linear, ease-in, ease-out, ease-in-out, 
                     ease-in-cubic, ease-out-cubic, ease-in-out-cubic,
                     ease-in-sine, ease-out-sine, ease-in-out-sine,
                     bounce, bounce-in
        """
        if easing in self.EASING_FUNCTIONS:
            self.easing = easing
        else:
            print(f"[WARNING] Unknown easing function '{easing}'. Using 'linear'.")
            self.easing = 'linear'
        return self

    def set_duration(self, duration: float) -> 'Motion':
        """Set animation duration (in seconds) and return self for chaining."""
        self.duration = max(0.01, duration)
        return self

    def set_loop(self, loop: bool, count: Optional[int] = None) -> 'Motion':
        """Enable/disable looping and return self for chaining."""
        self.loop = loop
        if count is not None:
            self.loop_count = count
        return self

    def set_delay(self, delay: float) -> 'Motion':
        """Set animation delay (in seconds) and return self for chaining."""
        self.delay = max(0, delay)
        return self

    def set_callback(self, on_complete: Optional[Callable] = None, 
                     on_update: Optional[Callable] = None) -> 'Motion':
        """Set animation callbacks and return self for chaining.
        
        Args:
            on_complete: Callback function called when animation completes
            on_update: Callback function called each frame with progress (0-1)
        """
        if on_complete is not None:
            self.on_complete = on_complete
        if on_update is not None:
            self.on_update = on_update
        return self

    def to(self, x: Optional[float] = None, y: Optional[float] = None,
            width: Optional[float] = None, height: Optional[float] = None,
            opacity: Optional[float] = None, rotation: Optional[float] = None) -> 'Motion':
        """Set target animation values and return self for chaining.
        
        Args:
            x: Target x position
            y: Target y position
            width: Target width
            height: Target height
            opacity: Target opacity (0-255)
            rotation: Target rotation in degrees
        """
        if x is not None:
            self.target_x = x
        if y is not None:
            self.target_y = y
        if width is not None:
            self.target_width = width
        if height is not None:
            self.target_height = height
        if opacity is not None:
            self.target_opacity = opacity
        if rotation is not None:
            self.target_rotation = rotation
        return self

    def get_list_easing_functions(self) -> List[str]:
        """Get list of available easing functions."""
        return list(self.EASING_FUNCTIONS.keys())

class Entity:
    """Basic game entity/container useful for world objects.

    This class lives alongside the UI widgets so that you can mix and match
    gameplay objects and UI elements in the same application.  It is intentionally
    lightweight; specialize it by subclassing or by attaching helper modules
    (collision manager, motion, audio, etc.).

    Features included:
    * rectangular position/size via ``self.rect``
    * optional image or colour fill
    * velocity/acceleration for simple physics
    * health/property dictionary for game state
    * ``update``/``draw`` hooks and ``collides_with`` helper
    * convenience methods for moving, setting image, and applying forces

    Example:

        player = Entity(50, 50, 32, 32, color=(0,200,0))
        player.velocity.x = 100  # pixels per second

        def game_loop(dt):
            player.update(dt)
            player.draw(screen)

    """
    def __init__(self, x: int, y: int, width: int, height: int,
                 image_path: Optional[str] = None, **kwargs):
        self.rect = pygame.Rect(x, y, width, height)
        self.kwargs = kwargs
        self.image: Optional[pygame.Surface] = None
        if image_path:
            try:
                self.image = pygame.image.load(image_path).convert_alpha()
                self.image = pygame.transform.scale(self.image, (width, height))
            except pygame.error:
                self.image = None
        # kinematics
        self.velocity = pygame.Vector2(0, 0)
        self.acceleration = pygame.Vector2(0, 0)

        self._handle_keyword_arguments()

    def _handle_keyword_arguments(self) -> None:
        self.mass = self.kwargs.get('mass', 1.0)
        self.velocity.x, self.velocity.y = self.kwargs.get('initial_velocity', pygame.Vector2(0, 0))
        self.acceleration.x, self.acceleration.y = self.kwargs.get('initial_acceleration', pygame.Vector2(0, 0))
        self.color = self.kwargs.get('color', (255, 255, 255))
        self.props: dict = self.kwargs.get('custom_data', {})
        self.visible: bool = self.kwargs.get('visible', True)
        self.active: bool = self.kwargs.get('active', True)
        self.control: bool = self.kwargs.get('control', False)
        self.controls: dict[int, Any] = self.kwargs.get('controls', {})

    # ---------- convenience methods ----------
    def set_image(self, image_path: str) -> None:
        try:
            self.image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (self.rect.width, self.rect.height))
        except pygame.error as e:
            print(f"[Entity] failed to load image '{image_path}': {e}")
            self.image = None

    def move(self, dx: float, dy: float) -> None:
        """Translate by delta values."""
        self.rect.x += int(dx)
        self.rect.y += int(dy)

    def move2(self, dx: float, dy: float) -> None:
        """Revert the y for easier visualizin."""
        self.rect.x += int(dx)
        self.rect.y -= int(dy)

    def goto(self, x: float, y: float) -> None:
        """Move the Entity to the desire location."""
        self.rect.x = x
        self.rect.y = y

    def apply_force(self, fx: float, fy: float) -> None:
        """Add to acceleration vector (F = m * a).

        If a mass was provided at construction the force is scaled by 1/mass so that
        lighter entities accelerate more for a given force.
        """
        if self.mass != 0:
            self.acceleration.x += fx / self.mass
            self.acceleration.y += fy / self.mass
        else:
            # zero mass behaves like immovable object, ignore applied force
            pass

    def apply_force_direction(self, f: float, angle: float) -> None:
        """Apply a force to the Entity on a certain angle."""
        fx = f * cos(radians(angle))
        fy = f * sin(radians(angle))

        self.apply_force(fx, fy)

    # ---------- core hooks ----------
    def update(self, delta_time: float, event: pygame.event.Event) -> None:
        """Update position using velocity/acceleration. Call from your main loop."""
        if not self.active:
            return
        # basic Euler integration
        self.velocity += self.acceleration * delta_time
        self.rect.x += int(self.velocity.x * delta_time)
        self.rect.y += int(self.velocity.y * delta_time)
        # reset acceleration each frame (unless persistent forces are desired)
        self.acceleration.update(0, 0)

        if self.controls:
            if event.type == pygame.KEYDOWN:
                for key, command in self.controls.items():
                    if event.key == key:
                        self.interpret_command(command)
                        
    def interpret_command(self, command: str) -> None:
        parts = command.split()
        if not parts:
            return
        instr = parts[0].lower()

        # determine axis and sign based on direction
        if instr in ('up', 'down'):
            axis = 'y'
            sign = -1 if instr == 'up' else 1
        elif instr in ('left', 'right'):
            axis = 'x'
            sign = -1 if instr == 'left' else 1
        else:
            return  # unsupported instruction

        # helper to extract integer from a string, returns None if no digits
        def _extract_int(s: str) -> Optional[int]:
            digits = ''.join(c for c in s if c.isdigit())
            return int(digits) if digits else None

        if len(parts) < 2:
            return

        sub = parts[1]
        if sub == 'motion':
            ease_type: Optional[str] = None
            value_num = None

            if len(parts) >= 3 and parts[2].startswith('-'):
                ease_type = parts[2][1:]
                if len(parts) >= 4:
                    value_num = _extract_int(parts[3])
            elif len(parts) >= 3:
                value_num = _extract_int(parts[2])

            if value_num is None:
                return

            # compute target coordinate based on axis
            if axis == 'x':
                current = self.rect.x
            else:
                current = self.rect.y
            target_coord = current + sign * value_num

            kwargs = {}
            if axis == 'x':
                kwargs['target_x'] = target_coord
            else:
                kwargs['target_y'] = target_coord

            if ease_type and ease_type in EASING_LIST:
                kwargs['easing'] = ease_type

            kwargs['duration'] = 1.0
            m = Motion(self, **kwargs)
            m.start()

        elif sub == 'absolute':
            if len(parts) >= 3:
                val = _extract_int(parts[2])
                if val is not None:
                    if axis == 'x':
                        self.rect.x = val
                    else:
                        self.rect.y = val
        else:
            val = _extract_int(sub)
            if val is not None:
                if axis == 'x':
                    self.rect.x += sign * val
                else:
                    self.rect.y += sign * val

    def draw(self, surface: pygame.Surface) -> None:
        """Render the entity onto the given surface."""
        if not self.visible:
            return
        if self.image:
            surface.blit(self.image, self.rect)
        else:
            pygame.draw.rect(surface, self.color, self.rect)

    # ---------- utility ----------
    def collides_with(self, other: 'Entity') -> bool:
        """Simple AABB collision check against another entity."""
        return self.rect.colliderect(other.rect)

    def distance_to(self, other: 'Entity') -> float:
        """Euclidean distance between centers."""
        center1 = pygame.Vector2(self.rect.center)
        center2 = pygame.Vector2(other.rect.center)
        return center1.distance_to(center2)

    def to_dict(self) -> dict:
        """Serialize basic state (useful for networking or save files)."""
        return {
            'x': self.rect.x,
            'y': self.rect.y,
            'width': self.rect.width,
            'height': self.rect.height,
            'props': self.props.copy()
        }

class Particle:
    """Single particle used for both visual effects and simulations.

    The particle is driven by simple kinematics and supports a broad range
    of configuration options.  You can provide exact values or ranges for
    velocity, direction, speed, color, size and lifespan.  A list of
    ``variations`` can also be supplied; each variation is a dict of
    keyword arguments plus an optional ``chance`` key that biases selection.

    ``type`` must be either ``'effect'`` or ``'simulation'`` and can be used
    by user code to treat groups of particles differently (for example,
    effects might be short-lived and not collide, whereas simulation particles
    could represent debris that interacts with the world).

    Usage example:

        p = Particle(100, 200,
                     speed_range=(50, 100),
                     direction_range=(0, 360),
                     color_range=((255,0,0),(255,255,0)),
                     size_range=(2,5),
                     lifespan=2.0,
                     type='effect')
    """

    def __init__(self, x: float, y: float, *,
                 type: str = 'effect',
                 velocity: Optional[pygame.Vector2] = None,
                 speed: Optional[float] = None,
                 direction: Optional[float] = None,
                 velocity_range: Optional[Tuple[Tuple[float, float], Tuple[float, float]]] = None,
                 speed_range: Optional[Tuple[float, float]] = None,
                 direction_range: Optional[Tuple[float, float]] = None,
                 acceleration: Optional[pygame.Vector2] = None,
                 gravity: float = 0.0,
                 color: Tuple[int, int, int] = (255, 255, 255),
                 color_range: Optional[Tuple[Tuple[int, int, int], Tuple[int, int, int]]] = None,
                 size: float = 2.0,
                 size_range: Optional[Tuple[float, float]] = None,
                 lifespan: float = 1.0,
                 fade_out: bool = True,
                 variations: Optional[List[dict]] = None,
                 rng: Optional[random.Random] = None,
                 **kwargs):
        # choose a random number generator
        self.rng = rng or random
        self.type = type
        self.x = float(x)
        self.y = float(y)

        # apply a random variation if supplied
        variation = None
        if variations:
            total = sum(v.get('chance', 1) for v in variations)
            pick = self.rng.uniform(0, total)
            acc_val = 0.0
            for v in variations:
                acc_val += v.get('chance', 1)
                if pick <= acc_val:
                    variation = v
                    break
        if variation:
            for k, v in variation.items():
                if k != 'chance':
                    kwargs[k] = v

        # physics setup
        self.acceleration = acceleration or pygame.Vector2(0, 0)
        # gravity is added as a constant downward acceleration on y axis
        self.acceleration.y += gravity

        # determine initial velocity
        if velocity is not None:
            self.velocity = velocity
        else:
            if speed is not None or direction is not None:
                spd = speed if speed is not None else (
                    self.rng.uniform(*speed_range) if speed_range else 0.0)
                ang = direction if direction is not None else (
                    self.rng.uniform(*direction_range) if direction_range else 0.0)
                rad = radians(ang)
                self.velocity = pygame.Vector2(spd * cos(rad), spd * sin(rad))
            elif velocity_range is not None:
                vx = self.rng.uniform(velocity_range[0][0], velocity_range[0][1])
                vy = self.rng.uniform(velocity_range[1][0], velocity_range[1][1])
                self.velocity = pygame.Vector2(vx, vy)
            else:
                self.velocity = pygame.Vector2(0, 0)

        # colour interpolation
        if color_range:
            self.color = color_range[0]
            self.end_color = color_range[1]
        else:
            self.color = color
            self.end_color = color

        # size assignment
        if size_range:
            self.size = self.rng.uniform(*size_range)
        else:
            self.size = size

        self.lifespan = lifespan
        self.age = 0.0
        self.fade_out = fade_out
        self.alpha = 255

        # copy any additional attributes
        for k, v in kwargs.items():
            setattr(self, k, v)

    def update(self, dt: float) -> bool:
        """Advance particle state by ``dt`` seconds.

        Returns ``True`` if the particle is still alive, ``False`` if it
        exceeded its lifespan and should be removed.
        """
        self.age += dt
        if self.age >= self.lifespan:
            return False

        # physics
        self.velocity += self.acceleration * dt
        self.x += self.velocity.x * dt
        self.y += self.velocity.y * dt

        # colour lerp
        if hasattr(self, 'end_color') and self.end_color != self.color:
            t = min(self.age / self.lifespan, 1.0)
            self.color = tuple(
                int(self.color[i] + (self.end_color[i] - self.color[i]) * t)
                for i in range(3)
            )

        # fade-out alpha
        if self.fade_out:
            self.alpha = max(0, int(255 * (1 - (self.age / self.lifespan))))

        return True

    def draw(self, surface: pygame.Surface) -> None:
        """Render the particle to the provided surface."""
        col = self.color
        if self.fade_out:
            col = (*col, self.alpha)
            temp = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(temp, col, (int(self.size), int(self.size)), int(self.size))
            surface.blit(temp, (self.x - self.size, self.y - self.size))
        else:
            pygame.draw.circle(surface, col, (int(self.x), int(self.y)), int(self.size))


class Emit:
    """Manages the creation and lifecycle of a group of ``Particle``s.

    The emitter can produce a fixed number of particles at once (a burst) or
    generate them continuously at a given rate.  Behaviour of the spawned
    particles is driven by keyword arguments forwarded to ``Particle``.
    """

    def __init__(self, x: float, y: float, particle_kwargs: Optional[dict] = None,
                 rate: float = 0.0, burst: bool = False, burst_count: int = 0,
                 continuous: bool = False, spawn_per_step: int = 1,
                 rng: Optional[random.Random] = None):
        self.x = x
        self.y = y
        self.particle_kwargs = particle_kwargs.copy() if particle_kwargs else {}
        self.rate = rate
        self.burst = burst
        self.burst_count = burst_count
        self.continuous = continuous
        self.spawn_per_step = spawn_per_step
        self.particles: List[Particle] = []
        self.timer = 0.0
        self.rng = rng or random

    def emit(self, count: Optional[int] = None) -> None:
        """Generate ``count`` new particles (or a default amount).

        ``count`` overrides the emitter's per-step or burst settings when
        provided.
        """
        if count is None:
            if self.burst:
                count = self.burst_count
            else:
                count = self.spawn_per_step
        for _ in range(count):
            kw = self.particle_kwargs.copy()
            # include emitter position by default
            kw.setdefault('x', self.x)
            kw.setdefault('y', self.y)
            p = Particle(self.x, self.y, **kw)
            self.particles.append(p)

    def update(self, dt: float) -> None:
        """Update emitter and its particles, spawning new ones if configured."""
        if self.continuous and self.rate > 0:
            self.timer += dt
            interval = 1.0 / self.rate
            while self.timer >= interval:
                self.emit(1)
                self.timer -= interval

        alive: List[Particle] = []
        for p in self.particles:
            if p.update(dt):
                alive.append(p)
        self.particles = alive

    def draw(self, surface: pygame.Surface) -> None:
        for p in self.particles:
            p.draw(surface)

    def clear(self) -> None:
        """Remove all existing particles immediately."""
        self.particles.clear()