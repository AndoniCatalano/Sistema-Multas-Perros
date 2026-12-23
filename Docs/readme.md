# Documentación

## Descripción

Este proyecto consiste en una API REST para gestionar tutores, perros y multas. El objetivo es registrar infracciones cometidas por perros y asociar cada multa al tutor responsable.

## Modelo de datos

El sistema está compuesto por tres entidades:

- **Tutores:** almacenan la información de los dueños de los perros.
- **Perros:** contienen los datos de cada perro y una referencia a su tutor.
- **Multas:** registran las infracciones cometidas por un perro asociado a su vez a un tutor.

Las relaciones son:

- Un tutor puede tener varios perros.
- Un perro pertenece a un único tutor.
- Un perro puede tener varias multas.
- Cada multa pertenece a un solo perro y tutor.

## Funcionamiento

El flujo del sistema es el siguiente:

1. Se registra un tutor.
2. Se registra uno o más perros asociados al tutor.
3. Cuando un perro comete una infracción, se crea una multa.
4. La multa queda vinculada al perro y, por medio de esa relación, se puede identificar al tutor responsable.

## Interfaz web

La interfaz se conecta con esta API y está organizada en `Frontend/index.html`, `Frontend/css/styles.css` y scripts JavaScript por responsabilidad en `Frontend/js/` (sesión, navegación, tutores, perros, gatos, multas y usuarios). Para iniciarla localmente:

1. Desde la raíz del proyecto, instalar las dependencias con `.venv\Scripts\python.exe -m pip install -r requirements.txt`.
2. Iniciar la API con `cd Backend` y `..\.venv\Scripts\python.exe -m uvicorn main:app --reload`.
3. Abrir `Frontend/index.html` en el navegador.
4. Si la API está en otra dirección, cambiarla desde **Configuración de conexión** en la pantalla de acceso.

El acceso usa las credenciales y roles existentes: el administrador puede crear usuarios y, al seleccionar una cuenta, cambiar su contraseña o eliminarla. El personal puede administrar tutores, perros, gatos y multas.

El recorrido de carga es contextual: los tutores se registran desde Inicio; perros y gatos se administran desde su padrón o desde el perfil del tutor; las multas se pueden asociar a cualquier animal. Las secciones Perros y Gatos permiten consultar y filtrar sus respectivos padrones.

Al registrar un perro, se requiere una foto JPG o PNG. La API limita la carga a 15 MB y la resolución a 50 megapíxeles, la corrige según su orientación, la reduce a un máximo de 1600 × 1600 píxeles y la guarda como JPEG comprimido en `Public/`. La base de datos almacena la ruta relativa; los archivos de fotos se excluyen del control de versiones.

Para agregar cinco tutores y cinco perros ilustrativos de prueba a la base configurada en `Backend/.env`, desde la raíz ejecutá `cd Backend` y luego `..\.venv\Scripts\python.exe -m Seeds.datosPruebaSeed`. La carga evita duplicar registros y guarda las imágenes JPEG comprimidas en `Public/`; si los perros de prueba ya existen, actualiza solamente sus categorías de edad y tamaño.

Para habilitar gatos en una base existente, aplicá `Backend/Migraciones/001_gatos_y_multas.sql` en PostgreSQL. La migración crea la tabla `gatos` y permite que una multa se asocie a un perro o a un gato. Luego podés ejecutar `cd Backend` y `..\.venv\Scripts\python.exe -m Seeds.gatosSeed` para cargar gatos de prueba.