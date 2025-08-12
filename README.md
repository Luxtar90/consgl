# Constelación Interactiva - Sistema Solar en OpenGL

Una aplicación interactiva del sistema solar desarrollada en Python con OpenGL que permite explorar los planetas con texturas realistas y obtener información detallada de cada uno.

## Características

- **Visualización 3D realista** del sistema solar con todos los planetas
- **Texturas únicas** para cada planeta
- **Órbitas animadas** con velocidades proporcionales reales
- **Selección interactiva** de planetas con el mouse
- **Panel de información** detallada para cada planeta
- **Controles de cámara** intuitivos (rotación y zoom)
- **Fondo estrellado** para ambiente espacial

## Requisitos del Sistema

- Python 3.7 o superior
- Windows, macOS o Linux
- Tarjeta gráfica compatible con OpenGL

## Instalación

1. **Clona o descarga** este proyecto
2. **Instala las dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Genera las texturas** (opcional - se crean automáticamente):
   ```bash
   python create_textures.py
   ```

4. **Ejecuta la aplicación**:
   ```bash
   python constellation.py
   ```

## Controles

- **Click y arrastra**: Rotar la cámara alrededor del sistema solar
- **Rueda del ratón**: Zoom in/out
- **Click en un planeta**: Seleccionar y mostrar información
- **ESC**: Salir de la aplicación

## Planetas Incluidos

1. **Sol** - Estrella central con efecto luminoso
2. **Mercurio** - El planeta más cercano al Sol
3. **Venus** - El planeta más caliente
4. **Tierra** - Nuestro hogar con océanos y continentes
5. **Marte** - El planeta rojo
6. **Júpiter** - El gigante gaseoso con la Gran Mancha Roja
7. **Saturno** - Famoso por sus anillos
8. **Urano** - Gigante de hielo con rotación única
9. **Neptuno** - El planeta más lejano con vientos extremos

## Información Mostrada

Para cada planeta se muestra:
- Tipo de planeta
- Diámetro
- Distancia del Sol
- Período orbital
- Temperatura
- Satélites principales
- Características especiales

## Estructura del Proyecto

```
consgl/
├── constellation.py      # Aplicación principal
├── requirements.txt     # Dependencias
├── README.md           # Este archivo
└── textures/           # Carpeta de texturas (se crea automáticamente)
    ├── sun.jpg
    ├── mercury.jpg
    ├── venus.jpg
    ├── earth.jpg
    ├── mars.jpg
    ├── jupiter.jpg
    ├── saturn.jpg
    ├── uranus.jpg
    └── neptune.jpg
```

## Personalización

Puedes personalizar la aplicación modificando:

- **Velocidades orbitales** en la función `create_planets()`
- **Colores y texturas** en `create_textures.py`
- **Información de planetas** en el diccionario `planets_data`
- **Controles de cámara** ajustando `mouse_sensitivity` y `zoom_speed`

## Solución de Problemas

**Error de texturas**: Si las texturas no se cargan correctamente, ejecuta:
```bash
python create_textures.py
```

**Rendimiento lento**: Reduce el número de segmentos de las esferas modificando los parámetros `slices` y `stacks` en `draw_sphere()`.

**Problemas de OpenGL**: Asegúrate de tener los drivers de tu tarjeta gráfica actualizados.

## Tecnologías Utilizadas

- **Python 3.x**
- **PyOpenGL** - Renderizado 3D
- **Pygame** - Ventana y eventos
- **NumPy** - Cálculos matemáticos
- **Pillow (PIL)** - Procesamiento de imágenes

## Autor

Desarrollado para exploración educativa del sistema solar.

¡Disfruta explorando el cosmos! 🌌🪐
