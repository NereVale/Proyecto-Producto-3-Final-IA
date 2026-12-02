IDENTIFICADOR DE BILLETES Y MONEDA MEXICANOS

PRODUCTO III-UNIDA III

MATERIA: INTELIGENCIA ARTIFICIAL

Aplicación de escritorio desarrollada en Python con interfaz gráfica (Tkinter) que utiliza un modelo de inteligencia artificial entrenado en Teachable Machine para identificar billetes o monedas a partir de una imagen cargada o en tiempo real mediante la cámara web. Además, incluye síntesis de voz para anunciar el resultado en voz alta.


CARACTERISTICAS PRINCIPALES

Interfaz gráfica intuitiva: Desarrollada con Tkinter, fácil de usar.

Dos modos de entrada:

 Carga de archivos: Permite seleccionar imágenes desde el equipo (.jpg, .jpeg, .png, .bmp, .webp).

 Cámara en vivo: Captura video en tiempo real desde la cámara web usando OpenCV y congela el cuadro al momento de analizar.

 Reconocimiento con IA: Procesa las imágenes y realiza predicciones utilizando un modelo de Keras (keras_model.h5).

 Umbral de confianza: Solo acepta identificaciones con una certeza igual o superior al 60%, evitando falsos positivos.

 Retroalimentación por voz: Anuncia el resultado identificado en español mediante pyttsx3 sin congelar la interfaz (ejecución en hilo secundario).


REQUISITOS PREVIOS

Para ejecutar este proyecto necesitas tener instalado Python 3.8 o superior y las siguientes librerías:

 tensorflow (para cargar y ejecutar el modelo de Keras)

 pillow (para el procesamiento y visualización de imágenes)

 numpy (para el manejo de arreglos numéricos)

 opencv-python (para el acceso y captura de la cámara web)

 pyttsx3 (para la conversión de texto a voz offline)


INSTALACIÓN

Clona o descarga este repositorio en tu computadora.

Abre una terminal o símbolo del sistema en la carpeta del proyecto.

Instala todas las dependencias necesarias ejecutando el siguiente comando: ( pip install tensorflow pillow numpy opencv-python pyttsx3 )


ESTRUCTURA DEL PROYECTO

Para que el programa funcione correctamente, es indispensable que los archivos del modelo exportado desde Teachable Machine estén en la misma carpeta que el script principal:

proyecto-billetes/

├── app_billetes.py    # Código fuente principal de la aplicación

├── keras_model.h5     # Modelo entrenado exportado de Teachable Machine (formato Keras)

├── labels.txt         # Archivo de etiquetas generado junto con el modelo

└── README.md          # Documentación del proyecto 


¿CÓMO USAR LA APLICACIÓN?

1.Ejecuta el script desde tu terminal: (python app_billetes.py)

2.En la ventana que se abrirá, elige una de las dos opciones:
 Haz clic en "Cargar imagen" para buscar una fotografía de un billete o moneda en tu computadora.
 Haz clic en "Cámara" para activar tu cámara web y enfocar el billete o moneda.

3.Presiona el botón verde "Enviar".

4.La aplicación mostrará en pantalla el nombre del billete o moneda identificado junto con el porcentaje de confianza, y lo leerá en voz alta.

PARÁMETROS CONFIGURABLES

Dentro del archivo app_billetes.py puedes ajustar fácilmente las siguientes constantes según tus necesidades:

 UMBRAL = 0.60: Nivel mínimo de confianza (de 0.0 a 1.0) requerido para dar por válida una identificación.

 ANCHO_VISTA, ALTO_VISTA = 480, 360: Dimensiones en píxeles del recuadro donde se previsualiza la imagen o cámara.

 TAMANO_MODELO = (224, 224): Resolución esperada por el modelo de Teachable Machine (no se recomienda modificarla a menos que cambie el modelo).

