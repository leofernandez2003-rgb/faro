# Track 01: Privacidad y datos personales

## Planteamiento (texto del evento)

> La privacidad no se protege solo borrando el nombre o el RUT. Un modelo puede deducir quién eres a partir del contexto.

**Pregunta del jurado:**
> «Aunque un mensaje no tenga mi nombre ni mi RUT, una IA podría adivinar quién soy con otros detalles, como mi comuna, mi trabajo o una enfermedad que menciono. ¿Cómo detecta eso su solución y cómo me avisa antes de que envíe el mensaje?»

Lo que evalúan: (1) detectar **cuasi-identificadores**, que son datos que solos no identifican pero combinados sí; (2) avisar **antes de enviar**, no después.

---

## Fuentes

### 1. Ley 21.719 de datos personales (Academia Judicial)
- Link: https://academiajudicial.cl/recursos/actualizaciones-normativas/ley-21-719-que-regula-la-proteccion-y-el-tratamiento-de-los-datos-personales-y-crea-la-agencia-de-proteccion-de-datos-personales/
- Medio: Academia Judicial de Chile, sección "Actualizaciones normativas" (ficha breve con un PDF resumen y un link a la ley en LeyChile, idNorma=1209272).
- **Qué dice:**
  - La Ley 21.719 **transforma estructuralmente la Ley 19.628** (de 1999) en un estatuto moderno de protección de datos personales.
  - **Crea la Agencia de Protección de Datos Personales**, un organismo fiscalizador.
  - La ficha da como entrada en vigencia el **1 de diciembre de 2026**. Sin embargo, **la web de la Hackaconce dice que la Ley 21.855 la postergó al 15 de octubre de 2027**. Para el pitch usa la versión del evento: *"la ley ya está aprobada y entra en vigencia en octubre de 2027"*.
- **Para el pitch:** preséntala como "lo que viene". Las organizaciones van a tener que demostrar que tratan bien los datos, y una herramienta que evita filtrar datos personales ayuda a cumplir.

### 2. Los desafíos de la nueva ley (CIPER, 28 de enero de 2025)
- Link: https://www.ciperchile.cl/2025/01/28/los-desafios-de-la-nueva-ley-de-proteccion-de-datos-personales/
- Autor: Juan Carlos Lara, codirector ejecutivo de Derechos Digitales (columna de opinión).
- **Qué dice:**
  - La Ley 21.719 reemplaza a la Ley 19.628, que estuvo vigente desde 1999 con "25 años de cuestionamientos y modestas reformas". El trámite tomó **siete años**, un avance con "preocupante demora".
  - La nueva **Agencia** debe ser **independiente**, con **recursos suficientes** y **personal capacitado**. El reto es "monitorear y sancionar de manera efectiva".
  - Riesgos que señala: **biometría**, **discriminación algorítmica** y **falta de transparencia** en el uso de algoritmos.
  - Sobre las plataformas globales (Amazon, Meta, TikTok), la ley es necesaria pero **no garantiza por sí sola** poder supervisarlas desde Chile. Hacen falta **sanciones disuasivas** y **cooperación internacional**.
  - Propone **campañas de educación ciudadana** sobre protección de datos.
- **Para el pitch:** la ley no basta, también hace falta educación y herramientas que protejan a la persona en el momento en que comparte. Eso es lo que hace nuestra solución.

### 3. Samsung y ChatGPT (CPO Magazine, 13 de abril de 2023)
- Link: https://www.cpomagazine.com/cyber-security/samsung-employees-fed-sensitive-data-to-chatgpt-while-using-it-to-check-code-create-presentations/
- Autor: Scott Ikeda.
- **Qué pasó:**
  - Según The Economist Korea hubo **tres incidentes** en Samsung: dos programadores pegaron **código fuente** de la división de semiconductores en ChatGPT para revisarlo y optimizarlo, y un tercero subió la **grabación de una reunión interna** para convertirla en presentación.
  - En esa época, ChatGPT usaba lo que se le enviaba para **entrenar** el modelo, salvo que la organización llenara un formulario de exclusión. No se podían borrar datos puntuales: solo borrando la cuenta, en un proceso que podía tardar **hasta un mes**.
  - Samsung **había levantado una prohibición** de usar ChatGPT **solo tres semanas antes** de los incidentes.
  - Medidas de Samsung: limitar lo que cada persona puede subir a **1.024 bytes**, investigar los casos, advertir a todos los empleados y evaluar un **chatbot interno propio**.
  - Estudio de Cyberhaven: **8,2 %** de los trabajadores usaba ChatGPT en el trabajo, **6,5 %** pegó información de la empresa y **3,1 %** filtró información sensible. **Menos del 1 % de los empleados causó más del 80 %** de las filtraciones.
  - Regla práctica de un experto (Tanium): *si no se lo compartirías a alguien de la competencia, no se lo compartas a ChatGPT*. Además, lo que entra al modelo podría "sacársele" después con preguntas.
  - Empresas que lo prohibieron o restringieron: Verizon, Amazon, JP Morgan Chase, Wells Fargo, Bank of America, Goldman Sachs y Deutsche Bank. **Italia** fue el primer país en bloquear ChatGPT por el GDPR (no verificaba edad y no era transparente con los datos).
- **Para el pitch:** la gente pega datos sensibles en la IA sin darse cuenta. La solución tiene que actuar **antes** de enviar, porque después ya no se puede borrar.

### 4. Extraer datos de entrenamiento (Carlini et al., 2021)
- Link: https://arxiv.org/abs/2012.07805
- Título: *Extracting Training Data from Large Language Models*. Autores: Nicholas Carlini, Florian Tramèr, Eric Wallace, Matthew Jagielski, Ariel Herbert-Voss, Katherine Lee, Adam Roberts, Tom Brown, Dawn Song, Úlfar Erlingsson, Alina Oprea y Colin Raffel (Google, OpenAI, Stanford, Berkeley y otros). Publicado en USENIX Security 2021 (v1 en diciembre de 2020).
- **Qué demuestra:**
  - Un atacante que solo **le hace preguntas al modelo** puede recuperar textos **literales** con los que fue entrenado.
  - Lo probaron en **GPT-2** y extrajeron **cientos de secuencias** literales, entre ellas **nombres, teléfonos, correos y direcciones**, conversaciones de IRC, código y UUID.
  - Funciona aunque el dato aparezca **en un solo documento** del entrenamiento.
  - **Los modelos más grandes son más vulnerables** porque memorizan más.
  - Propone salvaguardas para entrenar modelos (por ejemplo, limpiar datos y entrenar con privacidad diferencial).
- **Para el pitch:** un dato que entra a una IA puede volver a salir. Por eso hay que limpiarlo **antes** de que llegue.

---

## Ideas de solución (de menor a mayor gancho)

1. **Filtro antes de enviar:** la persona escribe un mensaje (en un grupo de Facebook, a un desconocido o a un chatbot). Claude detecta los cuasi-identificadores (comuna, trabajo, edad, enfermedad, colegio de los hijos, horarios) y explica por qué **juntos** identifican. Muestra un semáforo y propone una versión generalizada ("una comuna de Concepción").
2. **"¿Qué sabe internet de ti?" (el dossier):** subes 5 posts y Claude arma el perfil que podría hacer un estafador (dónde vives, tu rutina, tus hijos), y después te dice qué borrar o cambiar. Es la que más impacta en una demo y se conecta con el Track 02, porque así consiguen los estafadores los datos para armar su historia.
3. **Escudo antes de pegar en una IA:** limpia un documento (ficha médica, contrato) de RUT, nombres y diagnósticos antes de mandarlo a ChatGPT o Claude, y después vuelve a poner los datos reales en la respuesta. Sirve para hospitales y oficinas, y responde directo al caso Samsung.

**Respuesta corta para el jurado:** *"Claude busca combinaciones de datos que juntos te identifican, te muestra cuáles son y por qué, y te propone una versión más general antes de que aprietes enviar. El análisis no guarda nada."*

**Riesgos de nuestra solución (para la hoja de riesgos):** el texto pasa por la API de Claude (hay que minimizarlo o anonimizarlo primero con reglas locales), falsos positivos que hacen que la gente ignore los avisos, y el dossier podría usarse para perfilar a otra persona (limitarlo a tus propios posts).
