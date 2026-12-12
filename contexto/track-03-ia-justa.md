# Track 03: IA justa e inclusiva

## Planteamiento (texto del evento)

> Auditar en vez de puntuar. La IA se usa para revisar, explicar o defender, nunca para clasificar o perfilar a personas.

**Pregunta del jurado:**
> «¿Qué variable usa su solución para decidir, y cómo saben que no está midiendo pobreza o falta de acceso?»

Lo que evalúan: si la solución **pone notas o clasifica personas, pierde**. La IA debe **auditar sistemas**, explicarle a una persona una decisión o ayudarla a defenderse. Hay que saber nombrar las **variables** y demostrar que no son una **variable proxy** de pobreza o de falta de acceso (una variable que en apariencia mide otra cosa, pero en el fondo mide eso).

---

## Fuentes

### 1. El Sistema Alerta Niñez (Derechos Digitales, 1 de abril de 2022)
- Link: https://www.derechosdigitales.org/en/recursos/the-child-alert-system-and-predicting-the-risk-of-violations-of-childrens-rights-in-chile/ (versión en español: https://www.derechosdigitales.org/recursos/sistema-alerta-ninez-y-la-prediccion-del-riesgo-de-vulneracion-de-derechos-de-la-infancia-en-chile/)
- Autor: Matías Valderrama. El contenido está en un informe PDF que no se pudo leer de forma automática. Lo de abajo sale de la ficha del caso y de los resúmenes del informe.
- **Qué es:**
  - Un sistema del Estado chileno que **estima y predice el riesgo** de que un niño, niña o adolescente **sufra vulneraciones de derechos** en el futuro, cruzando **datos administrativos** de distintas fuentes del Estado.
  - Genera un **"índice de riesgo"** para cada niño, que ordena los casos por **prioridad** para las **Oficinas Locales de la Niñez (OLN)**.
  - También es una plataforma para **registrar, gestionar y hacer seguimiento** de los casos de mayor riesgo.
  - Piloto desde **marzo de 2019**, a cargo de la **Subsecretaría de Evaluación Social** y la **Subsecretaría de la Niñez**. Lo desarrolló un privado con financiamiento público.
- **Críticas del informe:**
  - Riesgo de **centralizar y procesar información sensible** de niños en un solo sistema.
  - Pregunta si los **hogares de menos ingresos están sobrerrepresentados** en los datos y los de más ingresos subrepresentados. Es el mismo problema de la pregunta del jurado: si los datos vienen de los servicios públicos que usa la gente pobre, el sistema "ve" más riesgo donde hay más pobreza.
  - Dudas sobre si la metodología se aplica de forma pareja.
- **Para el pitch:** es el ejemplo chileno perfecto de **puntuar personas** con datos que pueden ser un proxy de pobreza.

### 2. IA usada por el Estado chileno (Derechos Digitales, proyecto "IA e Inclusión")
- Link: https://ia.derechosdigitales.org/en/casos/chile/
- Proyecto de Derechos Digitales con apoyo de IDRC (licencia CC BY 4.0). Investigador: Matías Valderrama.
- **Ficha del Sistema Alerta Niñez (checklist):**
  - Participación de la ciudadanía en la decisión de usarlo: **no**.
  - Evaluación de impacto en derechos humanos: **no**.
  - Auditorías: sí.
  - Uso de datos personales: **sí**.
  - Consentimiento específico de las familias: **no**.
  - Regulación general de datos personales: sí. Autoridad de protección de datos: **no** (en ese momento no existía).
- **Otros sistemas chilenos listados:** el **sistema predictivo del delito urbano** (aparece en la lista de casos, sin detalle en la página).
- **Para el pitch:** los sistemas del Estado que deciden sobre personas se implementaron **sin consentimiento ni evaluación de impacto**. Nuestra herramienta hace la auditoría que faltó.

### 3. Salta y el embarazo adolescente (TNI, "Lo que oculta la inteligencia artificial")
- Link: https://www.tni.org/es/art%C3%ADculo/lo-que-oculta-la-inteligencia-artificial
- **Qué pasó:**
  - En **2017**, el gobernador de **Salta** (Argentina), Juan Manuel Urtubey, firmó un convenio con **Microsoft** para usar IA en la prevención del **embarazo adolescente** y la **deserción escolar**. En 2017, más del **18 %** de los partos de la provincia fueron de menores de 19 años (**4.914** nacimientos, más de 13 al día).
  - El gobernador prometió predecir "cinco o seis años antes, **con nombre, apellido y domicilio**", qué niña estaba "en un **86 %** predestinada" a un embarazo adolescente. El gobierno habló de casi **90 %** de precisión en un piloto.
  - Participó también la **Fundación CONIN** (Abel Albino), activista contra el aborto y el uso de preservativos.
  - **Datos:** una encuesta hecha solo en **barrios de bajos ingresos** de Salta capital (2016-2017), a casi **300 mil personas**, de las cuales **12.692** eran niñas y adolescentes de 10 a 19 años. El consentimiento lo dieron **"los jefes de hogar"**, no las niñas. Las preguntas eran sobre edad, etnia, país de origen, agua caliente en la vivienda, cuántas personas viven en la casa y embarazos.
  - **Fallas técnicas** (Laboratorio de IA Aplicada de la UBA y la World Wide Web Foundation): los datos de evaluación **eran los mismos del entrenamiento** (precisión inflada), los datos **no servían** para predecir el futuro, los embarazos adolescentes suelen ocultarse o registrarse incompletos, y hubo **opacidad total** sobre bases, hipótesis y modelos.
  - **Fallas éticas:** estigmatiza a las niñas, ignora que **todos los embarazos de niñas y muchos de adolescentes son producto de una violación** (invisibiliza a los responsables) y no dice qué se haría con la lista. Vulnera la autonomía, la intimidad y los derechos sexuales.
  - **Fin:** el programa se discontinuó en **2019**, cuando Urtubey perdió la elección, no por las críticas.
  - Idea central del artículo: **no existe una IA neutral**. Personas deciden qué problema resolver, qué datos usar, qué medir y qué hacer con el resultado.
- **Para el pitch:** las variables "agua caliente" o "cuántos viven en la casa" **miden pobreza**, no riesgo de embarazo. Es el ejemplo exacto de lo que pregunta el jurado.

### 4. Un algoritmo de salud con sesgo (Obermeyer et al., *Science*, octubre de 2019)
- Link: https://pubmed.ncbi.nlm.nih.gov/31649194/
- Título: *Dissecting racial bias in an algorithm used to manage the health of populations*. Autores: Ziad Obermeyer, Brian Powers, Christine Vogeli y Sendhil Mullainathan. *Science* 366(6464):447-453. Tiene más de 2.600 citas.
- **Qué demuestra:**
  - Los sistemas de salud de EE. UU. usan **algoritmos comerciales** para elegir qué pacientes con necesidades complejas reciben **ayuda adicional**. El algoritmo estudiado afecta a **millones de pacientes**.
  - Con el **mismo puntaje de riesgo**, los pacientes **negros estaban bastante más enfermos** que los blancos, según las señales de enfermedades no controladas.
  - **Causa:** el algoritmo predice el **gasto en salud** y no la **enfermedad**. Como hay **acceso desigual** a la atención, se gasta **menos dinero** en pacientes negros, y el sistema los ve "más sanos".
  - Si se corrige, el porcentaje de pacientes negros que reciben ayuda adicional **sube de 17,7 % a 46,5 %**.
  - **Conclusión:** elegir una variable "cómoda" que parece buena (el gasto) en lugar de la que de verdad importa (la enfermedad) es una **fuente importante de sesgo** en muchos contextos.
- **Para el pitch:** es la respuesta de manual a la pregunta del jurado. **"Gasto" = "acceso"**: quien tiene menos acceso gasta menos y parece menos necesitado. Sebastián (enfermería) puede explicarlo con autoridad.

### 5. Gender Shades (MIT News, 11 de febrero de 2018)
- Link: https://news.mit.edu/2018/study-finds-gender-skin-type-bias-artificial-intelligence-systems-0212
- Estudio de **Joy Buolamwini** (MIT Media Lab) y **Timnit Gebru**, presentado en la conferencia FAT* (Fairness, Accountability and Transparency). Nota de Larry Hardesty.
- **Qué demuestra:**
  - Probaron **3 sistemas comerciales** de análisis facial (de grandes empresas, entre ellas IBM) para clasificar el género.
  - Armaron un set de **más de 1.200 imágenes** con más mujeres y personas de piel oscura, clasificadas con la **escala de Fitzpatrick** (6 tipos de piel) con ayuda de un dermatólogo.
  - **Error en hombres de piel clara: nunca más de 0,8 %. Error en mujeres de piel oscura: más de 20 % en un sistema y más de 34 % en los otros dos.** En la piel más oscura (tipo VI), dos sistemas fallaron en **46,5 % y 46,8 %** de los casos, casi como tirar una moneda.
  - Una empresa decía tener **más de 97 % de precisión**, pero su set de prueba era **más de 77 % hombres y más de 83 % blancos**. Los benchmarks pueden dar una **falsa sensación de progreso**.
  - IBM respondió con un modelo nuevo entrenado con medio millón de imágenes más balanceadas.
  - Origen: Buolamwini notó que el seguimiento facial de un proyecto artístico suyo no funcionaba con su propia cara.
- **Para el pitch:** un **promedio** alto puede ocultar un error enorme en un grupo. Hay que **desagregar** los resultados por grupo.

---

## Ideas de solución

1. **Detector de variables trampa (la recomendada):** le das a Claude las variables que usa un sistema (Alerta Niñez, un puntaje de salud o de crédito, la asignación de una beca) y te señala cuáles pueden estar midiendo **pobreza o falta de acceso** en lugar de lo que dicen medir (comuna, gasto, uso de salud pública, agua caliente, número de personas en la casa). Para cada una explica el **mecanismo** (como en Obermeyer), propone una **variable mejor** y una **pregunta de auditoría** (por ejemplo, "¿el error es igual en todas las comunas?"). **No puntúa personas, audita el sistema.**
2. **Auditoría desagregada:** con un CSV de decisiones (el kit podría traer datos), muestra la tasa de error o de aprobación **por grupo** (comuna, sexo, previsión FONASA o Isapre) y explica en lenguaje simple dónde está la brecha, como en Gender Shades.
3. **"Defiéndete":** una persona a la que un sistema le negó algo (beca, crédito, beneficio) pega la respuesta y Claude le explica qué variables pudieron pesar y le redacta una solicitud de revisión humana.

**Respuesta corta para el jurado:** *"Nuestra solución no decide sobre personas: revisa las variables de otros sistemas. Para cada variable preguntamos si cambia según el acceso o el ingreso, como el gasto en salud de Obermeyer, y si es así la marcamos y proponemos otra que mida la necesidad real."*

**Riesgos de nuestra solución:** que Claude marque variables por intuición y no con datos (hay que mostrar el razonamiento y, si hay datos, el cruce), que alguien use la herramienta para *esconder* el sesgo en vez de corregirlo, y que la herramienta tenga sus propios sesgos.
