"""
Motor Gráfico Waterfall v2.0
Sistema completo de janelas, sprites, sons e interação usando Pygame
"""

import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=UserWarning)

import pygame
import math
import threading
import time
from typing import Dict, List, Tuple, Optional, Any

# Inicializar Pygame
pygame.init()
pygame.mixer.init()

class WaterfallColor:
    """Cores predefinidas e utilitários de cor"""
    
    # Cores básicas
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (0, 0, 255)
    YELLOW = (255, 255, 0)
    MAGENTA = (255, 0, 255)
    CYAN = (0, 255, 255)
    
    # Cores avançadas
    ORANGE = (255, 165, 0)
    PURPLE = (128, 0, 128)
    PINK = (255, 192, 203)
    BROWN = (165, 42, 42)
    GRAY = (128, 128, 128)
    LIGHT_GRAY = (211, 211, 211)
    DARK_GRAY = (64, 64, 64)
    
    @staticmethod
    def rgb(r: int, g: int, b: int) -> Tuple[int, int, int]:
        """Criar cor RGB personalizada"""
        return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
    
    @staticmethod
    def from_name(color_name: str) -> Tuple[int, int, int]:
        """Converter nome de cor para RGB"""
        color_map = {
            'black': WaterfallColor.BLACK,
            'white': WaterfallColor.WHITE,
            'red': WaterfallColor.RED,
            'green': WaterfallColor.GREEN,
            'blue': WaterfallColor.BLUE,
            'yellow': WaterfallColor.YELLOW,
            'magenta': WaterfallColor.MAGENTA,
            'cyan': WaterfallColor.CYAN,
            'orange': WaterfallColor.ORANGE,
            'purple': WaterfallColor.PURPLE,
            'pink': WaterfallColor.PINK,
            'brown': WaterfallColor.BROWN,
            'gray': WaterfallColor.GRAY,
            'grey': WaterfallColor.GRAY,
            'light_gray': WaterfallColor.LIGHT_GRAY,
            'dark_gray': WaterfallColor.DARK_GRAY
        }
        return color_map.get(color_name.lower(), WaterfallColor.WHITE)

class WaterfallSprite:
    """Classe para sprites com movimento, animação e colisão"""
    
    def __init__(self, x: float = 0, y: float = 0, width: int = 32, height: int = 32):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.velocity_x = 0
        self.velocity_y = 0
        self.acceleration_x = 0
        self.acceleration_y = 0
        self.rotation = 0
        self.scale_x = 1.0
        self.scale_y = 1.0
        self.visible = True
        self.color = WaterfallColor.WHITE
        self.image = None
        self.animations = {}
        self.current_animation = None
        self.animation_frame = 0
        self.animation_speed = 0.1
        self.animation_timer = 0
        self.collision_enabled = True
        self.tags = []
        
    def load_image(self, image_path: str):
        """Carregar imagem para o sprite"""
        try:
            if os.path.exists(image_path):
                self.image = pygame.image.load(image_path).convert_alpha()
                self.width = self.image.get_width()
                self.height = self.image.get_height()
                return True
            else:
                print(f"[WARN] Imagem não encontrada: {image_path}")
                return False
        except Exception as e:
            print(f"[ERROR] Erro ao carregar imagem {image_path}: {e}")
            return False
    
    def set_color(self, color):
        """Definir cor do sprite"""
        if isinstance(color, str):
            self.color = WaterfallColor.from_name(color)
        elif isinstance(color, (list, tuple)) and len(color) >= 3:
            self.color = (color[0], color[1], color[2])
        else:
            self.color = WaterfallColor.WHITE
    
    def move(self, dx: float, dy: float):
        """Mover sprite por delta"""
        self.x += dx
        self.y += dy
    
    def set_position(self, x: float, y: float):
        """Definir posição absoluta"""
        self.x = x
        self.y = y
    
    def set_velocity(self, vx: float, vy: float):
        """Definir velocidade"""
        self.velocity_x = vx
        self.velocity_y = vy
    
    def set_acceleration(self, ax: float, ay: float):
        """Definir aceleração"""
        self.acceleration_x = ax
        self.acceleration_y = ay
    
    def rotate(self, angle: float):
        """Rotacionar sprite"""
        self.rotation = (self.rotation + angle) % 360
    
    def scale(self, scale_x: float, scale_y: float = None):
        """Escalar sprite"""
        self.scale_x = scale_x
        self.scale_y = scale_y if scale_y is not None else scale_x
    
    def update(self, delta_time: float):
        """Atualizar física e animações"""
        # Atualizar velocidade com aceleração
        self.velocity_x += self.acceleration_x * delta_time
        self.velocity_y += self.acceleration_y * delta_time
        
        # Atualizar posição com velocidade
        self.x += self.velocity_x * delta_time
        self.y += self.velocity_y * delta_time
        
        # Atualizar animação
        if self.current_animation and self.current_animation in self.animations:
            self.animation_timer += delta_time
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                frames = self.animations[self.current_animation]
                self.animation_frame = (self.animation_frame + 1) % len(frames)
    
    def get_rect(self) -> pygame.Rect:
        """Obter retângulo de colisão"""
        return pygame.Rect(self.x, self.y, self.width * self.scale_x, self.height * self.scale_y)
    
    def collides_with(self, other: 'WaterfallSprite') -> bool:
        """Verificar colisão com outro sprite"""
        if not self.collision_enabled or not other.collision_enabled:
            return False
        return self.get_rect().colliderect(other.get_rect())
    
    def distance_to(self, other: 'WaterfallSprite') -> float:
        """Calcular distância para outro sprite"""
        dx = self.x - other.x
        dy = self.y - other.y
        return math.sqrt(dx * dx + dy * dy)
    
    def add_tag(self, tag: str):
        """Adicionar tag ao sprite"""
        if tag not in self.tags:
            self.tags.append(tag)
    
    def has_tag(self, tag: str) -> bool:
        """Verificar se sprite tem tag"""
        return tag in self.tags
    
    def draw(self, screen):
        """Desenhar sprite na tela"""
        if not self.visible:
            return
            
        if self.image:
            # Desenhar imagem
            image = self.image
            
            # Aplicar escala
            if self.scale_x != 1.0 or self.scale_y != 1.0:
                new_width = int(self.width * self.scale_x)
                new_height = int(self.height * self.scale_y)
                image = pygame.transform.scale(image, (new_width, new_height))
            
            # Aplicar rotação
            if self.rotation != 0:
                image = pygame.transform.rotate(image, -self.rotation)
            
            # Calcular posição centralizada
            rect = image.get_rect()
            rect.center = (self.x + self.width // 2, self.y + self.height // 2)
            
            screen.blit(image, rect)
        else:
            # Desenhar retângulo colorido
            rect = pygame.Rect(self.x, self.y, self.width * self.scale_x, self.height * self.scale_y)
            pygame.draw.rect(screen, self.color, rect)

class WaterfallSound:
    """Sistema de áudio para música e efeitos sonoros"""
    
    def __init__(self):
        self.sounds = {}
        self.music_volume = 0.7
        self.sfx_volume = 0.8
        self.music_playing = False
    
    def load_sound(self, name: str, file_path: str) -> bool:
        """Carregar efeito sonoro"""
        try:
            if os.path.exists(file_path):
                sound = pygame.mixer.Sound(file_path)
                sound.set_volume(self.sfx_volume)
                self.sounds[name] = sound
                print(f"[SOUND] Som carregado: {name}")
                return True
            else:
                print(f"[WARN] Arquivo de som não encontrado: {file_path}")
                return False
        except Exception as e:
            print(f"[ERROR] Erro ao carregar som {name}: {e}")
            return False
    
    def play_sound(self, name: str, loops: int = 0) -> bool:
        """Reproduzir efeito sonoro"""
        if name in self.sounds:
            try:
                self.sounds[name].play(loops)
                return True
            except Exception as e:
                print(f"[ERROR] Erro ao reproduzir som {name}: {e}")
                return False
        else:
            print(f"[WARN] Som não encontrado: {name}")
            return False
    
    def stop_sound(self, name: str):
        """Parar efeito sonoro"""
        if name in self.sounds:
            self.sounds[name].stop()
    
    def load_music(self, file_path: str) -> bool:
        """Carregar música de fundo"""
        try:
            if os.path.exists(file_path):
                pygame.mixer.music.load(file_path)
                pygame.mixer.music.set_volume(self.music_volume)
                print(f"[MUSIC] Música carregada: {file_path}")
                return True
            else:
                print(f"[WARN] Arquivo de música não encontrado: {file_path}")
                return False
        except Exception as e:
            print(f"[ERROR] Erro ao carregar música: {e}")
            return False
    
    def play_music(self, loops: int = -1):
        """Reproduzir música de fundo"""
        try:
            pygame.mixer.music.play(loops)
            self.music_playing = True
        except Exception as e:
            print(f"[ERROR] Erro ao reproduzir música: {e}")
    
    def stop_music(self):
        """Parar música de fundo"""
        pygame.mixer.music.stop()
        self.music_playing = False
    
    def pause_music(self):
        """Pausar música de fundo"""
        pygame.mixer.music.pause()
    
    def resume_music(self):
        """Retomar música de fundo"""
        pygame.mixer.music.unpause()
    
    def set_music_volume(self, volume: float):
        """Definir volume da música (0.0 a 1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)
    
    def set_sfx_volume(self, volume: float):
        """Definir volume dos efeitos sonoros (0.0 a 1.0)"""
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.sfx_volume)

class WaterfallInput:
    """Sistema de entrada para teclado e mouse"""
    
    def __init__(self):
        self.keys_pressed = set()
        self.keys_just_pressed = set()
        self.keys_just_released = set()
        self.mouse_x = 0
        self.mouse_y = 0
        self.mouse_buttons = [False, False, False]  # Left, Middle, Right
        self.mouse_just_clicked = [False, False, False]
        self.mouse_just_released = [False, False, False]
    
    def update(self, events):
        """Atualizar estado de entrada com eventos"""
        self.keys_just_pressed.clear()
        self.keys_just_released.clear()
        self.mouse_just_clicked = [False, False, False]
        self.mouse_just_released = [False, False, False]
        
        for event in events:
            if event.type == pygame.KEYDOWN:
                self.keys_pressed.add(event.key)
                self.keys_just_pressed.add(event.key)
            elif event.type == pygame.KEYUP:
                self.keys_pressed.discard(event.key)
                self.keys_just_released.add(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button <= 3:
                    self.mouse_buttons[event.button - 1] = True
                    self.mouse_just_clicked[event.button - 1] = True
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button <= 3:
                    self.mouse_buttons[event.button - 1] = False
                    self.mouse_just_released[event.button - 1] = True
        
        # Atualizar posição do mouse
        self.mouse_x, self.mouse_y = pygame.mouse.get_pos()
    
    def is_key_pressed(self, key) -> bool:
        """Verificar se tecla está pressionada"""
        if isinstance(key, str):
            key = getattr(pygame, f'K_{key.lower()}', None)
        return key in self.keys_pressed if key else False
    
    def is_key_just_pressed(self, key) -> bool:
        """Verificar se tecla foi pressionada neste frame"""
        if isinstance(key, str):
            key = getattr(pygame, f'K_{key.lower()}', None)
        return key in self.keys_just_pressed if key else False
    
    def is_key_just_released(self, key) -> bool:
        """Verificar se tecla foi solta neste frame"""
        if isinstance(key, str):
            key = getattr(pygame, f'K_{key.lower()}', None)
        return key in self.keys_just_released if key else False
    
    def is_mouse_pressed(self, button: int = 0) -> bool:
        """Verificar se botão do mouse está pressionado (0=esquerdo, 1=meio, 2=direito)"""
        return self.mouse_buttons[button] if 0 <= button < 3 else False
    
    def is_mouse_just_clicked(self, button: int = 0) -> bool:
        """Verificar se botão do mouse foi clicado neste frame"""
        return self.mouse_just_clicked[button] if 0 <= button < 3 else False
    
    def is_mouse_just_released(self, button: int = 0) -> bool:
        """Verificar se botão do mouse foi solto neste frame"""
        return self.mouse_just_released[button] if 0 <= button < 3 else False
    
    def get_mouse_position(self) -> Tuple[int, int]:
        """Obter posição do mouse"""
        return (self.mouse_x, self.mouse_y)

class WaterfallWindow:
    """Janela principal do jogo com motor gráfico completo"""
    
    def __init__(self, width: int = 800, height: int = 600, title: str = "Waterfall Game"):
        self.width = width
        self.height = height
        self.title = title
        self.screen = None
        self.clock = pygame.time.Clock()
        self.running = False
        self.fps = 60
        self.background_color = WaterfallColor.BLACK
        
        # Sistemas
        self.sprites = []
        self.sound_system = WaterfallSound()
        self.input_system = WaterfallInput()
        
        # Buffer de comandos de desenho
        self.draw_commands = []
        
        # Timing
        self.last_time = time.time()
        self.delta_time = 0
        
        # Callbacks
        self.update_callback = None
        self.draw_callback = None
        
        print(f"[Window] Janela Waterfall criada: {width}x{height}")
    
    def create(self) -> bool:
        """Criar e abrir a janela"""
        try:
            self.screen = pygame.display.set_mode((self.width, self.height))
            pygame.display.set_caption(self.title)
            self.running = True
            print(f"[OK] Janela aberta: {self.title}")
            return True
        except Exception as e:
            print(f"[ERROR] Erro ao criar janela: {e}")
            return False
    
    def close(self):
        """Fechar janela"""
        self.running = False
        if self.screen:
            pygame.quit()
            print("[CLOSE] Janela fechada")
    
    def set_fps(self, fps: int):
        """Definir FPS alvo"""
        self.fps = max(1, fps)
    
    def set_background_color(self, color):
        """Definir cor de fundo"""
        if isinstance(color, str):
            self.background_color = WaterfallColor.from_name(color)
        elif isinstance(color, (list, tuple)) and len(color) >= 3:
            self.background_color = (color[0], color[1], color[2])
    
    def add_sprite(self, sprite: WaterfallSprite):
        """Adicionar sprite à cena"""
        if sprite not in self.sprites:
            self.sprites.append(sprite)
    
    def remove_sprite(self, sprite: WaterfallSprite):
        """Remover sprite da cena"""
        if sprite in self.sprites:
            self.sprites.remove(sprite)
    
    def find_sprites_by_tag(self, tag: str) -> List[WaterfallSprite]:
        """Encontrar sprites por tag"""
        return [sprite for sprite in self.sprites if sprite.has_tag(tag)]
    
    def clear_sprites(self):
        """Remover todos os sprites"""
        self.sprites.clear()
    
    def set_update_callback(self, callback):
        """Definir função de atualização personalizada"""
        self.update_callback = callback
    
    def set_draw_callback(self, callback):
        """Definir função de desenho personalizada"""
        self.draw_callback = callback
    
    def update(self):
        """Atualizar lógica do jogo"""
        # Calcular delta time
        current_time = time.time()
        self.delta_time = current_time - self.last_time
        self.last_time = current_time
        
        # Processar eventos
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
        
        # Atualizar sistema de entrada
        self.input_system.update(events)
        
        # Atualizar sprites
        for sprite in self.sprites:
            sprite.update(self.delta_time)
        
        # Callback personalizado
        if self.update_callback:
            self.update_callback(self.delta_time)
    
    def draw(self):
        """Desenhar frame"""
        if not self.screen:
            return
            
        # Limpar tela
        self.screen.fill(self.background_color)
        
        # Desenhar sprites
        for sprite in self.sprites:
            sprite.draw(self.screen)
        
        # Processar comandos de desenho do buffer
        for cmd in self.draw_commands:
            try:
                if cmd[0] == 'rect':
                    _, x, y, width, height, color = cmd
                    color_rgb = WaterfallColor.from_name(color) if isinstance(color, str) else color
                    pygame.draw.rect(self.screen, color_rgb, (x, y, width, height))
                elif cmd[0] == 'circle':
                    _, x, y, radius, color = cmd
                    color_rgb = WaterfallColor.from_name(color) if isinstance(color, str) else color
                    pygame.draw.circle(self.screen, color_rgb, (x, y), radius)
                elif cmd[0] == 'line':
                    _, x1, y1, x2, y2, color, width = cmd
                    color_rgb = WaterfallColor.from_name(color) if isinstance(color, str) else color
                    pygame.draw.line(self.screen, color_rgb, (x1, y1), (x2, y2), width)
                elif cmd[0] == 'text':
                    _, text, x, y, size, color = cmd
                    font = pygame.font.Font(None, size)
                    color_rgb = WaterfallColor.from_name(color) if isinstance(color, str) else color
                    text_surface = font.render(text, True, color_rgb)
                    self.screen.blit(text_surface, (x, y))
            except Exception as e:
                print(f"[ERROR] Erro ao processar comando de desenho: {e}")
        
        # Callback personalizado
        if self.draw_callback:
            self.draw_callback(self.screen)
        
        # Limpar buffer para o próximo frame
        self.draw_commands.clear()
        
        # Atualizar display
        pygame.display.flip()
    
    def run_frame(self):
        """Executar um frame completo"""
        if not self.running:
            return False
            
        self.update()
        self.draw()
        self.clock.tick(self.fps)
        return True
    
    def run(self):
        """Loop principal do jogo"""
        if not self.create():
            return
            
        print("[GAME] Iniciando loop do jogo...")
        
        while self.running:
            if not self.run_frame():
                break
        
        self.close()
    
    def run_threaded(self):
        """Executar em thread separada"""
        thread = threading.Thread(target=self.run, daemon=True)
        thread.start()
        return thread
    
    # Métodos de desenho direto
    def draw_rect(self, x: int, y: int, width: int, height: int, color):
        """Desenhar retângulo (adiciona ao buffer)"""
        self.draw_commands.append(('rect', x, y, width, height, color))
    
    def draw_circle(self, x: int, y: int, radius: int, color):
        """Desenhar círculo (adiciona ao buffer)"""
        self.draw_commands.append(('circle', x, y, radius, color))
    
    def draw_line(self, x1: int, y1: int, x2: int, y2: int, color, width: int = 1):
        """Desenhar linha (adiciona ao buffer)"""
        self.draw_commands.append(('line', x1, y1, x2, y2, color, width))
    
    def draw_text(self, text: str, x: int, y: int, size: int = 24, color="white"):
        """Desenhar texto (adiciona ao buffer)"""
        self.draw_commands.append(('text', str(text), x, y, size, color))

# Instância global da janela
_current_window = None

def get_current_window() -> Optional[WaterfallWindow]:
    """Obter janela atual"""
    return _current_window

def set_current_window(window: WaterfallWindow):
    """Definir janela atual"""
    global _current_window
    _current_window = window

