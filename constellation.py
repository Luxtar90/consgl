# =============================================================================
# CONSTELACIÓN INTERACTIVA AVANZADA - SISTEMA SOLAR
# =============================================================================
# Este archivo implementa una visualización 3D interactiva del sistema solar
# usando OpenGL y Pygame. Permite explorar planetas, ver información detallada
# y navegar por el espacio con controles intuitivos.
# =============================================================================

# Importaciones necesarias para el proyecto
import pygame          # Para manejo de ventanas, eventos y fuentes
import math            # Para cálculos matemáticos (trigonometría, etc.)
import numpy as np     # Para operaciones numéricas eficientes
from OpenGL.GL import *        # Funciones básicas de OpenGL
from OpenGL.GLU import *       # Funciones de utilidad de OpenGL
from PIL import Image          # Para procesamiento de imágenes y texturas
import os                      # Para manejo de archivos y rutas

# =============================================================================
# CLASE MOON (Luna)
# =============================================================================
# Representa un satélite natural que orbita alrededor de un planeta
class Moon:
    def __init__(self, name, radius, distance, orbital_speed, color=(0.8, 0.8, 0.8)):
        """
        Inicializa una luna con sus propiedades básicas
        
        Args:
            name (str): Nombre de la luna
            radius (float): Radio de la luna
            distance (float): Distancia desde el centro del planeta
            orbital_speed (float): Velocidad de rotación orbital
            color (tuple): Color RGB de la luna (por defecto gris claro)
        """
        self.name = name                    # Nombre identificativo
        self.radius = radius                # Radio visual de la luna
        self.distance = distance            # Distancia desde el planeta
        self.orbital_speed = orbital_speed  # Velocidad de rotación
        self.angle = 0                      # Ángulo actual de rotación
        self.color = color                  # Color RGB de la luna
        
    def update(self, dt):
        """
        Actualiza la posición de la luna basada en el tiempo
        
        Args:
            dt (float): Delta time (tiempo transcurrido desde el último frame)
        """
        # Incrementa el ángulo basado en la velocidad y el tiempo
        self.angle += self.orbital_speed * dt
        
    def get_position(self, planet_pos):
        """
        Calcula la posición 3D de la luna relativa al planeta
        
        Args:
            planet_pos (list): Posición 3D del planeta [x, y, z]
            
        Returns:
            list: Posición 3D de la luna [x, y, z]
        """
        # Calcula la posición usando trigonometría circular
        x = planet_pos[0] + self.distance * math.cos(self.angle)
        z = planet_pos[2] + self.distance * math.sin(self.angle)
        return [x, planet_pos[1], z]  # Mantiene la misma altura Y que el planeta

# =============================================================================
# CLASE PLANET (Planeta)
# =============================================================================
# Representa un cuerpo celeste del sistema solar con todas sus propiedades
class Planet:
    def __init__(self, name, radius, distance, orbital_speed, texture_path, info, color=(1,1,1)):
        """
        Inicializa un planeta con todas sus propiedades astronómicas
        
        Args:
            name (str): Nombre del planeta
            radius (float): Radio visual del planeta
            distance (float): Distancia desde el Sol
            orbital_speed (float): Velocidad de rotación orbital
            texture_path (str): Ruta a la textura del planeta
            info (dict): Diccionario con información científica del planeta
            color (tuple): Color RGB por defecto (por defecto blanco)
        """
        self.name = name                    # Nombre identificativo
        self.radius = radius                # Radio visual del planeta
        self.distance = distance            # Distancia desde el Sol
        self.orbital_speed = orbital_speed  # Velocidad de rotación orbital
        self.angle = 0                      # Ángulo actual de rotación
        self.texture_id = None              # ID de la textura OpenGL
        self.texture_path = texture_path    # Ruta al archivo de textura
        self.info = info                    # Información científica del planeta
        self.selected = False               # Estado de selección
        self.color = color                  # Color RGB del planeta
        self.moons = []                     # Lista de lunas del planeta
        self.has_rings = False              # Indica si el planeta tiene anillos
        self.ring_inner = 0                 # Radio interno de los anillos
        self.ring_outer = 0                 # Radio externo de los anillos
        self.trail_points = []              # Puntos para dibujar el rastro orbital
        self.max_trail_points = 50          # Máximo número de puntos del rastro
        
    def add_moon(self, moon):
        """
        Agrega una luna al planeta
        
        Args:
            moon (Moon): Objeto luna a agregar
        """
        self.moons.append(moon)
        
    def add_rings(self, inner_radius, outer_radius):
        """
        Agrega anillos al planeta (como Saturno)
        
        Args:
            inner_radius (float): Radio interno de los anillos
            outer_radius (float): Radio externo de los anillos
        """
        self.has_rings = True
        self.ring_inner = inner_radius
        self.ring_outer = outer_radius
        
    def update(self, dt):
        """
        Actualiza el estado del planeta y sus lunas
        
        Args:
            dt (float): Delta time desde el último frame
        """
        # Actualiza la posición orbital del planeta
        self.angle += self.orbital_speed * dt
        
        # Actualiza el rastro orbital
        pos = self.get_position()
        self.trail_points.append(pos.copy())
        if len(self.trail_points) > self.max_trail_points:
            self.trail_points.pop(0)  # Mantiene solo los últimos puntos
        
        # Actualiza todas las lunas del planeta
        for moon in self.moons:
            moon.update(dt)
        
    def get_position(self):
        """
        Calcula la posición 3D actual del planeta
        
        Returns:
            list: Posición 3D [x, y, z] del planeta
        """
        # Calcula la posición usando trigonometría circular
        x = self.distance * math.cos(self.angle)
        z = self.distance * math.sin(self.angle)
        return [x, 0, z]  # Los planetas están en el plano XZ (Y = 0)

# =============================================================================
# CLASE PRINCIPAL - CONSTELLATIONVIEWER
# =============================================================================
# Clase principal que maneja toda la visualización 3D del sistema solar
class ConstellationViewer:
    def __init__(self):
        """
        Inicializa el visor de constelaciones con todas las configuraciones
        """
        # Inicializa Pygame para manejo de ventanas y eventos
        pygame.init()
        
        # Configuración de la ventana
        self.width = 1200                    # Ancho de la ventana en píxeles
        self.height = 800                    # Alto de la ventana en píxeles
        self.screen = pygame.display.set_mode((self.width, self.height), 
                                            pygame.DOUBLEBUF | pygame.OPENGL)
        pygame.display.set_caption("🌌 Constelación Interactiva Avanzada - Sistema Solar 🪐")
        
        # Configuración de la cámara
        self.camera_distance = 50            # Distancia de la cámara desde el origen
        self.camera_angle_x = 20             # Ángulo de inclinación vertical (pitch)
        self.camera_angle_y = 0              # Ángulo de rotación horizontal (yaw)
        self.mouse_sensitivity = 0.5         # Sensibilidad del movimiento del ratón
        self.zoom_speed = 2                  # Velocidad del zoom
        
        # Sistema de selección e interfaz de usuario
        self.selected_planet = None          # Planeta actualmente seleccionado
        self.show_info = False               # Indica si mostrar el panel de información
        self.show_orbits = True              # Indica si mostrar las órbitas
        self.show_trails = True              # Indica si mostrar los rastros orbitales
        self.show_stars = True               # Indica si mostrar las estrellas de fondo
        self.glow_enabled = True             # Indica si habilitar efectos de brillo
        self.animation_speed = 1.0           # Velocidad de la animación (1.0 = normal)
        
        # Sistema de scroll para el panel de información
        self.info_scroll_offset = 0          # Offset actual del scroll
        self.max_scroll_offset = 0           # Máximo offset posible del scroll
        self.scroll_speed = 20               # Velocidad del scroll en píxeles
        
        # Inicializa OpenGL y crea los planetas
        self.init_opengl()                   # Configura OpenGL
        self.planets = self.create_planets() # Crea todos los planetas
        self.load_textures()                 # Carga las texturas de los planetas
        
        # Inicializa las fuentes para renderizado de texto
        pygame.font.init()
        self.font = pygame.font.Font(None, 24)        # Fuente normal
        self.title_font = pygame.font.Font(None, 32)  # Fuente para títulos
        
    def init_opengl(self):
        """
        Inicializa y configura OpenGL para renderizado 3D
        """
        # Habilita características básicas de OpenGL
        glEnable(GL_DEPTH_TEST)              # Prueba de profundidad para 3D
        glEnable(GL_TEXTURE_2D)              # Soporte para texturas 2D
        glEnable(GL_LIGHTING)                # Sistema de iluminación
        glEnable(GL_LIGHT0)                  # Luz principal (luz 0)
        
        # Configura la luz principal (Sol en el centro)
        glLightfv(GL_LIGHT0, GL_POSITION, [0, 0, 0, 1])  # Posición de la luz
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.2, 0.2, 0.2, 1])   # Luz ambiental
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 0.8, 1])   # Luz difusa (amarillenta)
        glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1])  # Luz especular
        
        # Configura las propiedades de los materiales
        glMaterialfv(GL_FRONT, GL_SPECULAR, [1.0, 1.0, 1.0, 1])  # Reflexión especular
        glMaterialf(GL_FRONT, GL_SHININESS, 50)                     # Brillo de la superficie
        
        # Configura el color de fondo (espacio oscuro)
        glClearColor(0.05, 0.05, 0.15, 1.0)  # Azul muy oscuro
        
    def create_planets(self):
        """
        Crea y configura todos los planetas del sistema solar
        
        Returns:
            list: Lista de objetos Planet configurados
        """
        # Datos completos de todos los planetas del sistema solar
        planets_data = [
            {
                'name': 'Sol',
                'radius': 4.0,
                'distance': 0,
                'orbital_speed': 0,
                'texture': 'sun.jpg',
                'color': (1.0, 1.0, 0.8),
                'info': {
                    'Tipo': 'Estrella G2V (Enana amarilla)',
                    'Diámetro': '1.39 millones km',
                    'Temperatura superficial': '5,778 K (5,505°C)',
                    'Temperatura del núcleo': '15.7 millones K',
                    'Masa': '1.989 × 10³⁰ kg (333,000 Tierras)',
                    'Composición': 'Hidrógeno (73%), Helio (25%), Otros (2%)',
                    'Edad': '4.6 mil millones de años',
                    'Luminosidad': '3.828 × 10²⁶ watts',
                    'Distancia a la Tierra': '149.6 millones km (1 UA)',
                    'Tiempo de luz': '8 minutos 20 segundos',
                    'Estado': 'Secuencia principal (50% de su vida)'
                }
            },
            {
                'name': 'Mercurio',
                'radius': 1.0,
                'distance': 10,
                'orbital_speed': 1.2,
                'texture': 'mercury.jpg',
                'color': (0.7, 0.7, 0.7),
                'info': {
                    'Tipo': 'Planeta rocoso (Terrestre)',
                    'Diámetro': '4,879 km',
                    'Distancia del Sol': '57.9 millones km (0.39 UA)',
                    'Período orbital': '88 días terrestres',
                    'Período de rotación': '59 días terrestres',
                    'Temperatura': '-173°C a 427°C',
                    'Gravedad': '3.7 m/s² (38% de la Tierra)',
                    'Atmósfera': 'Prácticamente inexistente',
                    'Satélites': '0',
                    'Características': 'Planeta más pequeño y más cercano al Sol',
                    'Exploración': 'Mariner 10, MESSENGER, BepiColombo'
                }
            },
            {
                'name': 'Venus',
                'radius': 1.4,
                'distance': 14,
                'orbital_speed': 0.9,
                'texture': 'venus.jpg',
                'color': (1.0, 0.8, 0.3),
                'info': {
                    'Tipo': 'Planeta rocoso (Terrestre)',
                    'Diámetro': '12,104 km',
                    'Distancia del Sol': '108.2 millones km (0.72 UA)',
                    'Período orbital': '225 días terrestres',
                    'Período de rotación': '243 días terrestres (retrógrado)',
                    'Temperatura': '462°C (efecto invernadero extremo)',
                    'Gravedad': '8.87 m/s² (90% de la Tierra)',
                    'Atmósfera': '96% CO₂, nubes de ácido sulfúrico',
                    'Presión atmosférica': '92 veces la de la Tierra',
                    'Satélites': '0',
                    'Características': 'Planeta más caliente del sistema solar',
                    'Exploración': 'Venera, Magellan, Venus Express'
                }
            },
            {
                'name': 'Tierra',
                'radius': 1.5,
                'distance': 18,
                'orbital_speed': 0.7,
                'texture': 'earth.jpg',
                'color': (0.3, 0.7, 1.0),
                'info': {
                    'Tipo': 'Planeta rocoso (Terrestre)',
                    'Diámetro': '12,756 km',
                    'Distancia del Sol': '149.6 millones km (1 UA)',
                    'Período orbital': '365.25 días',
                    'Período de rotación': '23h 56m 4s',
                    'Temperatura promedio': '15°C',
                    'Temperatura mínima': '-89.2°C (Antártida)',
                    'Temperatura máxima': '56.7°C (Valle de la Muerte)',
                    'Gravedad': '9.81 m/s²',
                    'Atmósfera': '78% N₂, 21% O₂, 1% otros gases',
                    'Presión atmosférica': '1 atm (101.325 kPa)',
                    'Satélites': '1 (Luna)',
                    'Vida': 'Presente y diversa',
                    'Agua': '71% de la superficie cubierta',
                    'Características': 'Único planeta conocido con vida'
                }
            },
            {
                'name': 'Marte',
                'radius': 1.0,
                'distance': 20,
                'orbital_speed': 0.4,
                'texture': 'mars.jpg',
                'color': (0.8, 0.3, 0.2),
                'info': {
                    'Tipo': 'Planeta rocoso (Terrestre)',
                    'Diámetro': '6,792 km',
                    'Distancia del Sol': '227.9 millones km (1.52 UA)',
                    'Período orbital': '687 días terrestres',
                    'Período de rotación': '24h 37m 22s',
                    'Temperatura': '-140°C a 20°C',
                    'Temperatura promedio': '-63°C',
                    'Gravedad': '3.71 m/s² (38% de la Tierra)',
                    'Atmósfera': '95% CO₂, 2.7% N₂, 1.6% Ar',
                    'Presión atmosférica': '0.6% de la Tierra',
                    'Satélites': '2 (Fobos y Deimos)',
                    'Características': 'Planeta rojo, casquetes polares',
                    'Agua': 'Hielo en polos y bajo superficie',
                    'Exploración': 'Viking, Pathfinder, Curiosity, Perseverance',
                    'Futuro': 'Objetivo de colonización humana'
                }
            },
            {
                'name': 'Júpiter',
                'radius': 2.5,
                'distance': 28,
                'orbital_speed': 0.2,
                'texture': 'jupiter.jpg',
                'color': (0.8, 0.6, 0.4),
                'info': {
                    'Tipo': 'Gigante gaseoso (Joviano)',
                    'Diámetro': '142,984 km',
                    'Distancia del Sol': '778.5 millones km (5.2 UA)',
                    'Período orbital': '11.86 años terrestres',
                    'Período de rotación': '9h 56m (más rápido del sistema)',
                    'Temperatura': '-110°C en la atmósfera superior',
                    'Temperatura del núcleo': '24,000°C',
                    'Gravedad': '24.79 m/s² (2.5 veces la Tierra)',
                    'Composición': 'Hidrógeno (75%), Helio (24%), Otros (1%)',
                    'Satélites': '95+ confirmados',
                    'Lunas principales': 'Ío, Europa, Ganimedes, Calisto',
                    'Características': 'Gran Mancha Roja, anillos débiles',
                    'Campo magnético': '14 veces más fuerte que la Tierra',
                    'Exploración': 'Pioneer, Voyager, Galileo, Juno'
                }
            },
            {
                'name': 'Saturno',
                'radius': 2.2,
                'distance': 35,
                'orbital_speed': 0.15,
                'texture': 'saturn.jpg',
                'color': (0.9, 0.8, 0.6),
                'info': {
                    'Tipo': 'Gigante gaseoso (Joviano)',
                    'Diámetro': '120,536 km',
                    'Distancia del Sol': '1.43 mil millones km (9.5 UA)',
                    'Período orbital': '29.46 años terrestres',
                    'Período de rotación': '10h 34m',
                    'Temperatura': '-140°C en la atmósfera superior',
                    'Temperatura del núcleo': '11,700°C',
                    'Gravedad': '10.44 m/s² (1.06 veces la Tierra)',
                    'Composición': 'Hidrógeno (96%), Helio (3%), Otros (1%)',
                    'Satélites': '146+ confirmados',
                    'Lunas principales': 'Titán, Encélado, Rea, Dione',
                    'Características': 'Sistema de anillos prominente',
                    'Anillos': 'Compuestos principalmente de hielo y roca',
                    'Densidad': 'Menor que el agua (flotaría en un océano)',
                    'Exploración': 'Pioneer, Voyager, Cassini-Huygens'
                }
            },
            {
                'name': 'Urano',
                'radius': 1.8,
                'distance': 42,
                'orbital_speed': 0.1,
                'texture': 'uranus.jpg',
                'color': (0.4, 0.7, 0.8),
                'info': {
                    'Tipo': 'Gigante de hielo',
                    'Diámetro': '51,118 km',
                    'Distancia del Sol': '2.87 mil millones km (19.2 UA)',
                    'Período orbital': '84.01 años terrestres',
                    'Período de rotación': '17h 14m (rotación lateral)',
                    'Temperatura': '-224°C (más frío del sistema solar)',
                    'Temperatura del núcleo': '4,727°C',
                    'Gravedad': '8.69 m/s² (0.89 veces la Tierra)',
                    'Composición': 'Hidrógeno (83%), Helio (15%), Metano (2%)',
                    'Satélites': '27+ confirmados',
                    'Lunas principales': 'Miranda, Ariel, Umbriel, Titania, Oberón',
                    'Características': 'Rotación lateral (eje inclinado 98°)',
                    'Anillos': '13 anillos verticales',
                    'Color': 'Azul verdoso por el metano',
                    'Exploración': 'Voyager 2 (única visita)'
                }
            },
            {
                'name': 'Neptuno',
                'radius': 1.7,
                'distance': 48,
                'orbital_speed': 0.08,
                'texture': 'neptune.jpg',
                'color': (0.2, 0.4, 0.8),
                'info': {
                    'Tipo': 'Gigante de hielo',
                    'Diámetro': '49,528 km',
                    'Distancia del Sol': '4.50 mil millones km (30.1 UA)',
                    'Período orbital': '164.8 años terrestres',
                    'Período de rotación': '16h 6m',
                    'Temperatura': '-218°C en la atmósfera superior',
                    'Temperatura del núcleo': '5,100°C',
                    'Gravedad': '11.15 m/s² (1.14 veces la Tierra)',
                    'Composición': 'Hidrógeno (80%), Helio (19%), Metano (1%)',
                    'Satélites': '16+ confirmados',
                    'Luna principal': 'Tritón (orbita retrógrada)',
                    'Características': 'Vientos más rápidos del sistema solar',
                    'Velocidad del viento': 'Hasta 2,100 km/h',
                    'Anillos': '6 anillos principales',
                    'Color': 'Azul profundo por el metano',
                    'Exploración': 'Voyager 2 (única visita)',
                    'Descubrimiento': '1846 (predicho matemáticamente)'
                }
            }
        ]
        
        # Crea objetos Planet a partir de los datos
        planets = []
        for data in planets_data:
            planet = Planet(
                data['name'],
                data['radius'],
                data['distance'],
                data['orbital_speed'],
                data['texture'],
                data['info'],
                data.get('color', (1, 1, 1))
            )
            
            # Agrega lunas específicas a ciertos planetas
            if data['name'] == 'Tierra':
                moon = Moon('Luna', 0.3, 3, 2.0, (0.9, 0.9, 0.8))
                planet.add_moon(moon)
            elif data['name'] == 'Saturno':
                titan = Moon('Titán', 0.4, 5, 1.2, (1.0, 0.8, 0.6))
                planet.add_moon(titan)
                # Agrega anillos a Saturno
                planet.add_rings(3.5, 6.0)
            planets.append(planet)
        
        return planets
    
    def load_texture(self, image_path):
        """
        Carga una textura desde un archivo de imagen
        
        Args:
            image_path (str): Ruta al archivo de imagen
            
        Returns:
            int: ID de la textura OpenGL creada
        """
        if not os.path.exists(image_path):
            # Crea una textura de color simple si la imagen no existe
            return self.create_default_texture()
            
        try:
            # Abre y procesa la imagen
            image = Image.open(image_path)
            image = image.convert('RGB')  # Convierte a formato RGB
            img_data = np.array(list(image.getdata()), np.uint8)  # Convierte a array numpy
            
            # Genera un nuevo ID de textura en OpenGL
            texture_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture_id)
            
            # Configura los parámetros de la textura
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)      # Repetición horizontal
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)      # Repetición vertical
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)  # Filtro de magnificación
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)  # Filtro de minimización
            
            # Sube los datos de la imagen a la textura OpenGL
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, image.size[0], image.size[1], 
                        0, GL_RGB, GL_UNSIGNED_BYTE, img_data)
            
            return texture_id
        except Exception as e:
            print(f"Error loading texture {image_path}: {e}")
            return self.create_default_texture()
    
    def create_default_texture(self):
        """
        Crea una textura simple por defecto cuando no se puede cargar la imagen
        
        Returns:
            int: ID de la textura OpenGL por defecto
        """
        # Crea una textura 64x64 blanca
        texture_data = np.full((64, 64, 3), 255, dtype=np.uint8)
        
        # Genera y configura la textura
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        
        # Sube los datos de la textura por defecto
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, 64, 64, 0, GL_RGB, GL_UNSIGNED_BYTE, texture_data)
        
        return texture_id
    
    def load_textures(self):
        """
        Carga todas las texturas de los planetas desde archivos de imagen
        """
        for planet in self.planets:
            texture_path = os.path.join('textures', planet.texture_path)
            planet.texture_id = self.load_texture(texture_path)
    
    def draw_sphere(self, radius, slices=32, stacks=32):
        """
        Dibuja una esfera texturizada usando OpenGL
        
        Args:
            radius (float): Radio de la esfera
            slices (int): Número de divisiones horizontales
            stacks (int): Número de divisiones verticales
        """
        quadric = gluNewQuadric()           # Crea un objeto quadric
        gluQuadricTexture(quadric, GL_TRUE) # Habilita texturas en el quadric
        gluQuadricNormals(quadric, GLU_SMOOTH) # Normales suaves para iluminación
        gluSphere(quadric, radius, slices, stacks) # Dibuja la esfera
        gluDeleteQuadric(quadric)           # Libera memoria del quadric
    
    def draw_sphere_with_glow(self, radius, slices=32, stacks=32, glow_color=None):
        """
        Dibuja una esfera con efecto de brillo opcional
        
        Args:
            radius (float): Radio de la esfera
            slices (int): Número de divisiones horizontales
            stacks (int): Número de divisiones verticales
            glow_color (tuple): Color del efecto de brillo (opcional)
        """
        if self.glow_enabled and glow_color:
            # Dibuja el efecto de brillo
            glDisable(GL_LIGHTING)          # Deshabilita iluminación para el brillo
            glEnable(GL_BLEND)              # Habilita mezcla de colores
            glBlendFunc(GL_SRC_ALPHA, GL_ONE) # Función de mezcla para brillo
            glColor4f(glow_color[0], glow_color[1], glow_color[2], 0.3) # Color con transparencia
            
            # Dibuja una esfera más grande para el brillo
            quadric = gluNewQuadric()
            gluSphere(quadric, radius * 1.3, slices//2, stacks//2)
            gluDeleteQuadric(quadric)
            
            glDisable(GL_BLEND)             # Deshabilita mezcla
            glEnable(GL_LIGHTING)           # Rehabilita iluminación
        
        # Dibuja la esfera principal
        self.draw_sphere(radius, slices, stacks)
    
    def draw_rings(self, inner_radius, outer_radius, segments=64):
        """
        Dibuja anillos planetarios (como los de Saturno)
        
        Args:
            inner_radius (float): Radio interno de los anillos
            outer_radius (float): Radio externo de los anillos
            segments (int): Número de segmentos para la forma circular
        """
        glDisable(GL_LIGHTING)              # Deshabilita iluminación para los anillos
        glEnable(GL_BLEND)                  # Habilita mezcla para transparencia
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA) # Mezcla estándar
        glColor4f(0.8, 0.7, 0.6, 0.6)     # Color marrón claro con transparencia
        
        # Dibuja múltiples bandas de anillos para efecto visual
        for i in range(5):
            ring_inner = inner_radius + i * (outer_radius - inner_radius) / 5
            ring_outer = inner_radius + (i + 1) * (outer_radius - inner_radius) / 5
            
            glBegin(GL_QUAD_STRIP)          # Comienza una tira de quads
            for j in range(segments + 1):
                angle = 2 * math.pi * j / segments
                cos_a = math.cos(angle)
                sin_a = math.sin(angle)
                
                # Dibuja los vértices del anillo
                glVertex3f(ring_inner * cos_a, 0, ring_inner * sin_a)
                glVertex3f(ring_outer * cos_a, 0, ring_outer * sin_a)
            glEnd()
        
        glDisable(GL_BLEND)                 # Deshabilita mezcla
        glEnable(GL_LIGHTING)               # Rehabilita iluminación
    
    def draw_planet(self, planet):
        """
        Dibuja un planeta con efectos (brillo, anillos, etc.)
        
        Args:
            planet (Planet): Objeto Planet a dibujar
        """
        glPushMatrix()
        
        pos = planet.get_position()
        glTranslatef(pos[0], pos[1], pos[2])
        
        # Vincula la textura
        if planet.texture_id:
            glBindTexture(GL_TEXTURE_2D, planet.texture_id)
        
        # Establece las propiedades del material
        if planet.selected:
            glMaterialfv(GL_FRONT, GL_EMISSION, [0.2, 0.2, 0.0, 1]) # Emisión para resaltar
        else:
            glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1]) # Sin emisión
        
        # Efectos especiales para diferentes planetas
        if planet.name == 'Sol':
            glDisable(GL_LIGHTING)
            glColor3f(*planet.color)
            # Añade efecto de brillo solar
            self.draw_sphere_with_glow(planet.radius, glow_color=planet.color)
            glEnable(GL_LIGHTING)
        else:
            glEnable(GL_LIGHTING)
            glColor3f(*planet.color)
            self.draw_sphere_with_glow(planet.radius)
        
        # Dibuja anillos si el planeta los tiene
        if planet.has_rings:
            self.draw_rings(planet.ring_inner, planet.ring_outer)
        
        # Dibuja lunas
        for moon in planet.moons:
            self.draw_moon(moon, pos)
        
        # Dibuja indicador de selección
        if planet.selected:
            self.draw_selection_indicator(planet.radius)
        
        glPopMatrix()
    
    def draw_selection_indicator(self, planet_radius):
        """
        Dibuja un indicador visual alrededor del planeta seleccionado
        
        Args:
            planet_radius (float): Radio visual del planeta
        """
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        # Dibuja múltiples anillos de selección
        for i in range(3):
            ring_radius = planet_radius * (1.5 + i * 0.3)
            alpha = 0.6 - i * 0.2
            glColor4f(0.0, 0.8, 1.0, alpha)
            
            glBegin(GL_LINE_LOOP)
            for j in range(32):
                angle = 2 * math.pi * j / 32
                x = ring_radius * math.cos(angle)
                y = ring_radius * math.sin(angle)
                glVertex3f(x, y, 0)
            glEnd()
        
        # Dibuja cruz de selección
        glColor4f(1.0, 1.0, 0.0, 0.8)
        glLineWidth(3)
        cross_size = planet_radius * 2.0
        
        glBegin(GL_LINES)
        # Línea horizontal
        glVertex3f(-cross_size, 0, 0)
        glVertex3f(cross_size, 0, 0)
        # Línea vertical
        glVertex3f(0, -cross_size, 0)
        glVertex3f(0, cross_size, 0)
        glEnd()
        
        glDisable(GL_BLEND)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
    
    def draw_moon(self, moon, planet_pos):
        """
        Dibuja una luna
        
        Args:
            moon (Moon): Objeto Moon a dibujar
            planet_pos (list): Posición 3D del planeta [x, y, z]
        """
        glPushMatrix()
        
        moon_pos = moon.get_position(planet_pos)
        glTranslatef(moon_pos[0], moon_pos[1], moon_pos[2])
        
        glDisable(GL_TEXTURE_2D)
        glColor3f(*moon.color)
        
        quadric = gluNewQuadric()
        gluSphere(quadric, moon.radius, 16, 16)
        gluDeleteQuadric(quadric)
        
        glEnable(GL_TEXTURE_2D)
        
        glPopMatrix()
    
    def draw_orbit_trail(self, planet):
        """
        Dibuja el rastro orbital animado
        
        Args:
            planet (Planet): Objeto Planet cuyo rastro se dibuja
        """
        if not self.show_orbits and not self.show_trails:
            return
            
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        if self.show_orbits and planet.distance > 0:
            # Dibuja la línea de órbita
            glColor4f(0.3, 0.3, 0.5, 0.4)
            glLineWidth(1)
            glBegin(GL_LINE_LOOP)
            for i in range(128):
                angle = 2 * math.pi * i / 128
                x = planet.distance * math.cos(angle)
                z = planet.distance * math.sin(angle)
                glVertex3f(x, 0, z)
            glEnd()
        
        if self.show_trails and len(planet.trail_points) > 1:
            # Dibuja el rastro con efecto de desvanecimiento
            glLineWidth(2)
            glBegin(GL_LINE_STRIP)
            for i, point in enumerate(planet.trail_points):
                alpha = i / len(planet.trail_points) * 0.8
                glColor4f(*planet.color, alpha)
                glVertex3f(*point)
            glEnd()
        
        glDisable(GL_BLEND)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
    
    def draw_stars(self):
        """
        Dibuja las estrellas de fondo
        """
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glColor3f(1.0, 1.0, 1.0)
        glPointSize(2)
        
        glBegin(GL_POINTS)
        # Genera algunas estrellas aleatorias
        np.random.seed(42)  # Para posiciones de estrellas consistentes
        for _ in range(200):
            x = np.random.uniform(-100, 100)
            y = np.random.uniform(-100, 100)
            z = np.random.uniform(-100, 100)
            glVertex3f(x, y, z)
        glEnd()
        
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
    
    def clear_texture_cache(self):
        """
        Limpia el caché de texturas para liberar memoria
        """
        if hasattr(self, '_texture_cache'):
            for texture_id in self._texture_cache.values():
                glDeleteTextures([texture_id])
            self._texture_cache.clear()
            print("🗑️ Caché de texturas limpiado")
    
    def handle_mouse_click(self, pos):
        """
        Maneja el clic del ratón para la selección de planetas con mejor precisión
        
        Args:
            pos (tuple): Coordenadas del clic del ratón en la pantalla
        """
        # Prepara matrices y viewport para desproyectar coordenadas de pantalla
        glPushMatrix()
        self.setup_camera()
        modelview_matrix = glGetDoublev(GL_MODELVIEW_MATRIX)
        proj_matrix = glGetDoublev(GL_PROJECTION_MATRIX)
        viewport = glGetIntegerv(GL_VIEWPORT)
        
        # Convierte de coordenadas de pantalla de Pygame (origen superior-izquierdo)
        # a coordenadas de ventana de OpenGL (origen inferior-izquierdo)
        win_x = float(pos[0])
        win_y = float(viewport[3] - pos[1])
        
        # Desproyecta a puntos cerca/lejos en el espacio del mundo
        near_point = gluUnProject(win_x, win_y, 0.0, modelview_matrix, proj_matrix, viewport)
        far_point = gluUnProject(win_x, win_y, 1.0, modelview_matrix, proj_matrix, viewport)
        glPopMatrix()
        
        closest_planet = None
        
        if near_point is not None and far_point is not None:
            # Definición del rayo: origen en near_point, dirección hacia far_point
            ray_direction = [far_point[0] - near_point[0],
                             far_point[1] - near_point[1],
                             far_point[2] - near_point[2]]
            ray_length = math.sqrt(ray_direction[0]**2 + ray_direction[1]**2 + ray_direction[2]**2)
            if ray_length > 0:
                ray_direction = [ray_direction[0]/ray_length, ray_direction[1]/ray_length, ray_direction[2]/ray_length]
                
                min_distance = float('inf')
                
                # Prueba de intersección con cada planeta como una esfera en planet_pos con radio planet.radius
                for planet in self.planets:
                    planet_pos = planet.get_position()
                    
                    # Vector desde el origen del rayo hasta el centro del planeta
                    to_center = [planet_pos[0] - near_point[0],
                                 planet_pos[1] - near_point[1],
                                 planet_pos[2] - near_point[2]]
                    
                    # Proyecta to_center sobre ray_direction
                    t = to_center[0]*ray_direction[0] + to_center[1]*ray_direction[1] + to_center[2]*ray_direction[2]
                    if t < 0:
                        continue  # detrás de la cámara
                    
                    # Punto más cercano en el rayo al centro de la esfera
                    closest_point = [near_point[0] + t*ray_direction[0],
                                     near_point[1] + t*ray_direction[1],
                                     near_point[2] + t*ray_direction[2]]
                    
                    # Distancia desde el punto más cercano al centro de la esfera
                    dx = closest_point[0] - planet_pos[0]
                    dy = closest_point[1] - planet_pos[1]
                    dz = closest_point[2] - planet_pos[2]
                    dist_to_center = math.sqrt(dx*dx + dy*dy + dz*dz)
                    
                    # Verificación de intersección rayo-esfera
                    if dist_to_center <= planet.radius:
                        # Distancia desde el punto de aproximación más cercana al punto de intersección de entrada a lo largo del rayo
                        thc = math.sqrt(max(0.0, planet.radius*planet.radius - dist_to_center*dist_to_center))
                        intersection_distance = t - thc
                        if intersection_distance < min_distance:
                            min_distance = intersection_distance
                            closest_planet = planet
        
        # Actualiza la selección
        for planet in self.planets:
            planet.selected = False
        
        if closest_planet:
            # Limpia el caché de texturas anterior si se selecciona un planeta diferente
            if self.selected_planet and self.selected_planet.name != closest_planet.name:
                self.clear_texture_cache()
            
            closest_planet.selected = True
            self.selected_planet = closest_planet
            self.show_info = True
            print(f"\n🌍 PLANETA SELECCIONADO: {closest_planet.name.upper()} 🌍")
            print("═" * 60)
            print(f"📊 INFORMACIÓN BÁSICA:")
            print(f"   • Tipo: {closest_planet.info.get('Tipo', 'N/A')}")
            print(f"   • Diámetro: {closest_planet.info.get('Diámetro', 'N/A')}")
            print(f"   • Distancia del Sol: {closest_planet.info.get('Distancia del Sol', 'N/A')}")
            if 'Temperatura' in closest_planet.info:
                print(f"   • Temperatura: {closest_planet.info['Temperatura']}")
            if 'Gravedad' in closest_planet.info:
                print(f"   • Gravedad: {closest_planet.info['Gravedad']}")
            if 'Satélites' in closest_planet.info:
                print(f"   • Satélites: {closest_planet.info['Satélites']}")
            print("═" * 60)
            print("💡 Presiona 'I' para mostrar/ocultar el panel de información completo")
            print("💡 Presiona 'H' para ver todos los controles")
        else:
            self.selected_planet = None
            self.show_info = False
            print("❌ No se seleccionó ningún planeta")
            print("💡 Haz clic en un planeta para seleccionarlo y ver su información")
    
    def setup_camera(self):
        """
        Configura la vista de la cámara
        """
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, self.width / self.height, 0.1, 200.0)
        
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        
        # Posición de la cámara
        cam_x = self.camera_distance * math.cos(math.radians(self.camera_angle_y)) * math.cos(math.radians(self.camera_angle_x))
        cam_y = self.camera_distance * math.sin(math.radians(self.camera_angle_x))
        cam_z = self.camera_distance * math.sin(math.radians(self.camera_angle_y)) * math.cos(math.radians(self.camera_angle_x))
        
        gluLookAt(cam_x, cam_y, cam_z,  # Posición de la cámara
                  0, 0, 0,              # Mira al origen
                  0, 1, 0)              # Vector hacia arriba
    
    def draw_info_panel(self):
        """
        Dibuja el fondo del panel de información mejorado para el planeta seleccionado
        """
        if not self.show_info or not self.selected_planet:
            return
        
        # Cambia a renderizado 2D para la interfaz de usuario
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        
        planet = self.selected_planet
        
        # Calcula las dimensiones del panel basadas en el contenido
        panel_width = 350
        title_height = 40
        info_height = len(planet.info) * 28 + 20
        panel_height = title_height + info_height + 20
        
        panel_x = self.width - panel_width - 20
        panel_y = 20
        
        # Dibuja el fondo del panel principal con borde
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        # Fondo principal
        glColor4f(0.1, 0.1, 0.2, 0.95)
        glBegin(GL_QUADS)
        glVertex2f(panel_x, panel_y)
        glVertex2f(panel_x + panel_width, panel_y)
        glVertex2f(panel_x + panel_width, panel_y + panel_height)
        glVertex2f(panel_x, panel_y + panel_height)
        glEnd()
        
        # Borde
        glColor4f(0.3, 0.6, 1.0, 0.8)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(panel_x, panel_y)
        glVertex2f(panel_x + panel_width, panel_y)
        glVertex2f(panel_x + panel_width, panel_y + panel_height)
        glVertex2f(panel_x, panel_y + panel_height)
        glEnd()
        
        # Título de fondo
        glColor4f(0.2, 0.4, 0.8, 0.9)
        glBegin(GL_QUADS)
        glVertex2f(panel_x, panel_y)
        glVertex2f(panel_x + panel_width, panel_y)
        glVertex2f(panel_x + panel_width, panel_y + title_height)
        glVertex2f(panel_x, panel_y + title_height)
        glEnd()
        
        glDisable(GL_BLEND)
        
        # Restaura el renderizado 3D
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
    
    def draw_complete_info_panel(self, planet):
        """
        Dibuja el panel de información mejorado con superposición de texto
        """
        if not self.show_info or not planet:
            return
            
        # Calcula las dimensiones del panel con scroll
        panel_width = 350
        title_height = 40
        content_height = len(planet.info) * 28 + 20
        panel_height = min(400, title_height + content_height + 20)  # Altura máxima 400px
        
        # Calcula los límites de scroll
        self.max_scroll_offset = max(0, content_height - (panel_height - title_height - 20))
        self.info_scroll_offset = max(0, min(self.info_scroll_offset, self.max_scroll_offset))
        
        panel_x = self.width - panel_width - 20
        panel_y = 20
        
        # Cambia a renderizado 2D para la interfaz de usuario
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        
        # Dibuja el fondo del panel principal con borde
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        # Fondo principal
        glColor4f(0.1, 0.1, 0.2, 0.95)
        glBegin(GL_QUADS)
        glVertex2f(panel_x, panel_y)
        glVertex2f(panel_x + panel_width, panel_y)
        glVertex2f(panel_x + panel_width, panel_y + panel_height)
        glVertex2f(panel_x, panel_y + panel_height)
        glEnd()
        
        # Borde
        glColor4f(0.3, 0.6, 1.0, 0.8)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(panel_x, panel_y)
        glVertex2f(panel_x + panel_width, panel_y)
        glVertex2f(panel_x + panel_width, panel_y + panel_height)
        glVertex2f(panel_x, panel_y + panel_height)
        glEnd()
        
        # Título de fondo
        glColor4f(0.2, 0.4, 0.8, 0.9)
        glBegin(GL_QUADS)
        glVertex2f(panel_x, panel_y)
        glVertex2f(panel_x + panel_width, panel_y)
        glVertex2f(panel_x + panel_width, panel_y + title_height)
        glVertex2f(panel_x, panel_y + title_height)
        glEnd()
        
        # Dibuja el indicador de scroll si es necesario
        if self.max_scroll_offset > 0:
            self.draw_scroll_indicator(panel_x, panel_y, panel_width, panel_height)
        
        glDisable(GL_BLEND)
        
        # Restaura el renderizado 3D
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        
        # Renderiza la superposición de texto solo una vez
        if not hasattr(self, '_texture_cache') or planet.name not in self._texture_cache:
            self.render_text_overlay(planet, panel_x, panel_y, panel_width, panel_height, title_height)
        else:
            # Solo dibuja la textura cacheada
            self.draw_cached_texture(planet, panel_x, panel_y, panel_width, panel_height)
    
    def draw_scroll_indicator(self, panel_x, panel_y, panel_width, panel_height):
        """
        Dibuja el indicador de scroll en el lado derecho del panel
        """
        # Fondo de la barra de scroll
        scroll_bar_x = panel_x + panel_width - 8
        scroll_bar_width = 6
        
        glColor4f(0.3, 0.3, 0.5, 0.6)
        glBegin(GL_QUADS)
        glVertex2f(scroll_bar_x, panel_y + 10)
        glVertex2f(scroll_bar_x + scroll_bar_width, panel_y + 10)
        glVertex2f(scroll_bar_x + scroll_bar_width, panel_y + panel_height - 10)
        glVertex2f(scroll_bar_x, panel_y + panel_height - 10)
        glEnd()
        
        # Pulgar (indicador de posición actual)
        if self.max_scroll_offset > 0:
            thumb_height = max(20, (panel_height - 20) * (panel_height - 20) / (self.max_scroll_offset + panel_height - 20))
            thumb_y = panel_y + 10 + (self.info_scroll_offset / self.max_scroll_offset) * (panel_height - 20 - thumb_height)
            
            glColor4f(0.6, 0.8, 1.0, 0.8)
            glBegin(GL_QUADS)
            glVertex2f(scroll_bar_x, thumb_y)
            glVertex2f(scroll_bar_x + scroll_bar_width, thumb_y)
            glVertex2f(scroll_bar_x + scroll_bar_width, thumb_y + thumb_height)
            glVertex2f(scroll_bar_x, thumb_y + thumb_height)
            glEnd()
        
        # Flechas de scroll
        arrow_size = 8
        # Flecha hacia arriba
        if self.info_scroll_offset > 0:
            glColor4f(0.8, 0.8, 1.0, 0.8)
            glBegin(GL_TRIANGLES)
            glVertex2f(scroll_bar_x + scroll_bar_width/2, panel_y + 15)
            glVertex2f(scroll_bar_x, panel_y + 15 + arrow_size)
            glVertex2f(scroll_bar_x + scroll_bar_width, panel_y + 15 + arrow_size)
            glEnd()
        
        # Flecha hacia abajo
        if self.info_scroll_offset < self.max_scroll_offset:
            glColor4f(0.8, 0.8, 1.0, 0.8)
            glBegin(GL_TRIANGLES)
            glVertex2f(scroll_bar_x + scroll_bar_width/2, panel_y + panel_height - 15)
            glVertex2f(scroll_bar_x, panel_y + panel_height - 15 - arrow_size)
            glVertex2f(scroll_bar_x + scroll_bar_width, panel_y + panel_height - 15 - arrow_size)
            glEnd()
    
    def draw_cached_texture(self, planet, panel_x, panel_y, panel_width, panel_height):
        """
        Dibuja la textura cacheada sin recrearla
        """
        if not hasattr(self, '_texture_cache') or planet.name not in self._texture_cache:
            return
            
        texture_id = self._texture_cache[planet.name]
        
        # Cambia a renderizado 2D para la superposición de texto
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        # Vincula y dibuja la textura cacheada con scroll
        glBindTexture(GL_TEXTURE_2D, texture_id)
        glColor4f(1.0, 1.0, 1.0, 1.0)
        
        # Calcula las coordenadas de textura para el scroll
        content_height = len(planet.info) * 28 + 20
        texture_height = max(panel_height, content_height)
        
        if texture_height > panel_height:
            # Calcula la posición de scroll en coordenadas de textura
            scroll_ratio = self.info_scroll_offset / (content_height - (panel_height - 40))
            scroll_ratio = max(0, min(1, scroll_ratio))
            
            # Coordenada de textura superior (posición desplazada)
            tex_top = scroll_ratio
            # Coordenada de textura inferior
            tex_bottom = tex_top + (panel_height / texture_height)
        else:
            # No se necesita scroll
            tex_top = 0
            tex_bottom = 1
        
        # Dibuja el cuadrángulo texturizado con scroll
        glBegin(GL_QUADS)
        glTexCoord2f(0, tex_bottom); glVertex2f(panel_x, panel_y)
        glTexCoord2f(1, tex_bottom); glVertex2f(panel_x + panel_width, panel_y)
        glTexCoord2f(1, tex_top); glVertex2f(panel_x + panel_width, panel_y + panel_height)
        glTexCoord2f(0, tex_top); glVertex2f(panel_x, panel_y + panel_height)
        glEnd()
        
        glDisable(GL_BLEND)
        glDisable(GL_TEXTURE_2D)
        
        # Restaura el renderizado 3D
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
    
    def render_text_overlay(self, planet, panel_x, panel_y, panel_width, panel_height, title_height):
        """
        Renderiza la superposición de texto usando una textura OpenGL en lugar de Pygame
        """
        try:
            # Inicializa el caché de texturas si no existe
            if not hasattr(self, '_texture_cache'):
                self._texture_cache = {}
            
            # Verifica si la textura ya existe para este planeta
            if planet.name in self._texture_cache:
                return
            
            # Crea una superficie para el texto con soporte de scroll
            content_height = len(planet.info) * 28 + 20
            texture_height = max(panel_height, content_height)
            text_surface = pygame.Surface((panel_width, texture_height), pygame.SRCALPHA)
            text_surface.fill((0, 0, 0, 0))  # Fondo transparente
            
            # Renderiza el título con fuente más grande y emojis
            title_text = self.title_font.render(f"🌍 {planet.name}", True, (255, 255, 255))
            title_rect = title_text.get_rect()
            title_rect.centerx = panel_width // 2
            title_rect.centery = title_height // 2
            text_surface.blit(title_text, title_rect)
            
            # Renderiza la información del planeta con emojis y offset de scroll
            y_offset = title_height + 10 - self.info_scroll_offset
            info_count = 0
            
            # Mapeo de emojis para diferentes tipos de información
            emoji_map = {
                'Tipo': '🔍',
                'Diámetro': '📏',
                'Distancia': '🌐',
                'Período': '⏰',
                'Temperatura': '🌡️',
                'Gravedad': '⚖️',
                'Atmósfera': '💨',
                'Satélites': '🛰️',
                'Composición': '🧪',
                'Edad': '📅',
                'Luminosidad': '💡',
                'Masa': '⚖️',
                'Características': '✨',
                'Exploración': '🚀',
                'Agua': '💧',
                'Vida': '🌱',
                'Anillos': '💍',
                'Campo magnético': '🧲',
                'Velocidad del viento': '💨',
                'Color': '🎨',
                'Descubrimiento': '🔍',
                'Futuro': '🔮',
                'Tiempo de luz': '⚡',
                'Estado': '📊'
            }
            
            for key, value in planet.info.items():
                # Obtiene el emoji para este tipo de información
                emoji = emoji_map.get(key, '📋')
                
                # Clave (nombre de la propiedad) con emoji - Color azul con mejor contraste
                key_text = self.font.render(f"{emoji} {key}:", True, (150, 220, 255))
                text_surface.blit(key_text, (10, y_offset))
                
                # Valor (valor de la propiedad) - Color blanco con mejor contraste
                if len(value) > 40:
                    # Divide en múltiples líneas
                    words = value.split()
                    lines = []
                    current_line = ""
                    for word in words:
                        if len(current_line + " " + word) <= 40:
                            current_line += (" " + word) if current_line else word
                        else:
                            if current_line:
                                lines.append(current_line)
                            current_line = word
                    if current_line:
                        lines.append(current_line)
                    
                    for i, line in enumerate(lines):
                        value_text = self.font.render(line, True, (255, 255, 255))
                        text_surface.blit(value_text, (20, y_offset + 20 + i * 20))
                    y_offset += 20 + len(lines) * 20
                else:
                    value_text = self.font.render(value, True, (255, 255, 255))
                    text_surface.blit(value_text, (20, y_offset + 20))
                    y_offset += 40
                info_count += 1
            
            print(f"📝 Renderizados {info_count} campos de información para {planet.name}")
            
            # Convierte la superficie de Pygame a una textura OpenGL
            texture_data = pygame.image.tostring(text_surface, 'RGBA', True)
            
            # Crea y vincula la textura
            texture_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture_id)
            
            # Establece los parámetros de la textura
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            
            # Sube los datos de la textura
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, panel_width, texture_height, 0, GL_RGBA, GL_UNSIGNED_BYTE, texture_data)
            
            # Almacena la textura en el caché
            self._texture_cache[planet.name] = texture_id
            
            print(f"✅ Textura creada y cacheada para {planet.name} (ID: {texture_id})")
            
        except Exception as e:
            print(f"❌ Error al renderizar texto: {e}")
            import traceback
            traceback.print_exc()
    
    def show_system_stats(self):
        """
        Muestra las estadísticas del sistema
        """
        print("\n🌎 ESTADÍSTICAS DEL SISTEMA SOLAR 🌎")
        print("═" * 60)
        print(f"📊 PLANETAS EN EL SISTEMA:")
        
        total_distance = 0
        planet_count = 0
        
        for planet in self.planets:
            if planet.name != 'Sol':
                planet_count += 1
                total_distance += planet.distance
                print(f"   • {planet.name}: {planet.distance} unidades")
        
        print(f"\n📈 ESTADÍSTICAS GENERALES:")
        print(f"   • Total de planetas: {planet_count}")
        print(f"   • Distancia promedio del Sol: {total_distance/planet_count:.1f} unidades")
        print(f"   • Planeta más cercano: Mercurio (10 unidades)")
        print(f"   • Planeta más lejano: Neptuno (48 unidades)")
        print(f"   • Velocidad orbital más rápida: Mercurio (1.2x)")
        print(f"   • Velocidad orbital más lenta: Neptuno (0.08x)")
        print("═" * 60)
        print("💡 CONSEJO: Usa los controles para explorar el sistema solar")
        print("   • O → Ver órbitas")
        print("   • T → Ver trails de movimiento")
        print("   • S → Ver estrellas de fondo")
        print("═" * 60)
    
    def run(self):
        """
        Bucle principal del juego
        """
        clock = pygame.time.Clock()
        running = True
        
        mouse_dragging = False
        last_mouse_pos = (0, 0)
        
        print("🌌 CONTROLES DE LA CONSTELACIÓN AVANZADA 🌌")
        print("═" * 50)
        print("🖱️  RATÓN:")
        print("   • Click y arrastra → Rotar cámara")
        print("   • Rueda del ratón → Zoom in/out")
        print("   • Click en planeta → Ver información detallada")
        print("   • Rueda del ratón (con panel abierto) → Scroll en información")
        print("")
        print("⌨️  TECLADO:")
        print("   • O → Alternar órbitas")
        print("   • T → Alternar trails (rastros)")
        print("   • S → Alternar estrellas")
        print("   • G → Alternar efectos de brillo")
        print("   • + / - → Velocidad de animación")
        print("   • ESPACIO → Pausar/Reanudar")
        print("   • I → Mostrar información del planeta seleccionado")
        print("   • H → Mostrar ayuda")
        print("   • P → Mostrar estadísticas del sistema solar")
        print("   • ESC → Salir")
        print("═" * 50)
        print("💡 CONSEJO: Haz clic en cualquier planeta para ver información detallada")
        print("   El planeta seleccionado se mostrará con un indicador azul")
        print("   💡 Usa la rueda del ratón para hacer scroll en la información")
        print("═" * 50)
        
        while running:
            dt = clock.tick(60) / 1000.0  # Delta time en segundos
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.clear_texture_cache()
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.clear_texture_cache()
                        running = False
                    elif event.key == pygame.K_o:
                        self.show_orbits = not self.show_orbits
                        print(f"Órbitas: {'ON' if self.show_orbits else 'OFF'}")
                    elif event.key == pygame.K_t:
                        self.show_trails = not self.show_trails
                        print(f"Trails: {'ON' if self.show_trails else 'OFF'}")
                    elif event.key == pygame.K_s:
                        self.show_stars = not self.show_stars
                        print(f"Estrellas: {'ON' if self.show_stars else 'OFF'}")
                    elif event.key == pygame.K_g:
                        self.glow_enabled = not self.glow_enabled
                        print(f"Efectos de brillo: {'ON' if self.glow_enabled else 'OFF'}")
                    elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                        self.animation_speed = min(3.0, self.animation_speed + 0.2)
                        print(f"Velocidad: {self.animation_speed:.1f}x")
                    elif event.key == pygame.K_MINUS:
                        self.animation_speed = max(0.1, self.animation_speed - 0.2)
                        print(f"Velocidad: {self.animation_speed:.1f}x")
                    elif event.key == pygame.K_SPACE:
                        self.animation_speed = 0.0 if self.animation_speed > 0 else 1.0
                        print(f"Animación: {'PAUSADA' if self.animation_speed == 0 else 'REANUDADA'}")
                    elif event.key == pygame.K_i:
                        self.show_info = not self.show_info
                        print(f"Información del planeta: {'ON' if self.show_info else 'OFF'}")
                    elif event.key == pygame.K_h:
                        print("💡 Ayuda:")
                        print("   • O → Alternar órbitas")
                        print("   • T → Alternar trails (rastros)")
                        print("   • S → Alternar estrellas")
                        print("   • G → Alternar efectos de brillo")
                        print("   • + / - → Velocidad de animación")
                        print("   • ESPACIO → Pausar/Reanudar")
                        print("   • I → Mostrar información del planeta seleccionado")
                        print("   • H → Mostrar ayuda")
                        print("   • ESC → Salir")
                        print("   💡 Rueda del ratón → Zoom (sin panel) / Scroll (con panel)")
                    elif event.key == pygame.K_p:
                        self.show_system_stats()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Click izquierdo
                        mouse_dragging = True
                        last_mouse_pos = pygame.mouse.get_pos()
                        self.handle_mouse_click(pygame.mouse.get_pos())
                    elif event.button == 4:  # Rueda del ratón arriba
                        if self.show_info and self.selected_planet:
                            # Scroll hacia arriba en el panel de información (mostrar contenido anterior)
                            self.info_scroll_offset = max(0, self.info_scroll_offset - self.scroll_speed)
                        else:
                            # Zoom in
                            self.camera_distance = max(10, self.camera_distance - self.zoom_speed)
                    elif event.button == 5:  # Rueda del ratón abajo
                        if self.show_info and self.selected_planet:
                            # Scroll hacia abajo en el panel de información (mostrar contenido posterior)
                            self.info_scroll_offset = min(self.max_scroll_offset, self.info_scroll_offset + self.scroll_speed)
                        else:
                            # Zoom out
                            self.camera_distance = min(100, self.camera_distance + self.zoom_speed)
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        mouse_dragging = False
                elif event.type == pygame.MOUSEMOTION:
                    if mouse_dragging:
                        mouse_pos = pygame.mouse.get_pos()
                        dx = mouse_pos[0] - last_mouse_pos[0]
                        dy = mouse_pos[1] - last_mouse_pos[1]
                        
                        self.camera_angle_y += dx * self.mouse_sensitivity
                        self.camera_angle_x += dy * self.mouse_sensitivity
                        self.camera_angle_x = max(-89, min(89, self.camera_angle_x))
                        
                        last_mouse_pos = mouse_pos
            
            # Actualiza los planetas con la velocidad de animación
            for planet in self.planets:
                planet.update(dt * self.animation_speed)
            
            # Renderiza
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            
            self.setup_camera()
            
            # Dibuja las estrellas
            self.draw_stars()
            
            # Dibuja los rastros orbitales
            for planet in self.planets:
                self.draw_orbit_trail(planet)
            
            # Dibuja los planetas
            for planet in self.planets:
                self.draw_planet(planet)
            
            # Dibuja el panel de información con superposición de texto en una función
            if self.show_info and self.selected_planet:
                self.draw_complete_info_panel(self.selected_planet)
            
            # Solo flip para actualizar todo
            pygame.display.flip()
        
        pygame.quit()

# =============================================================================
# PUNTO DE ENTRADA PRINCIPAL
# =============================================================================
# Esta sección se ejecuta solo cuando el archivo se ejecuta directamente
# (no cuando se importa como módulo)
if __name__ == "__main__":
    # Crea una instancia del visor de constelaciones
    viewer = ConstellationViewer()
    
    # Inicia el bucle principal de la aplicación
    viewer.run()
