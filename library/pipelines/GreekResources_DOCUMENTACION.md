# Documentación Detallada - GreekResources

## Descripción General

**GreekResources** es una colección completa de recursos para trabajar con textos bíblicos en griego, específicamente enfocada en la Septuaginta (LXX). Este proyecto proporciona herramientas y datos para el análisis lingüístico, lexicográfico y morfológico del griego bíblico, facilitando el acceso a diccionarios, léxicos y herramientas de estudio.

**Fecha de última actualización:** 23 de agosto de 2019  
**Licencia:** Creative Commons Attribution 4.0 International License  
**Atribución:** Open Scriptures Septuagint Project

---

## Estructura del Proyecto

### Archivos Principales

#### 1. **README.md** (1,711 bytes)
- Documentación principal del proyecto
- Describe el propósito y los recursos disponibles
- Proporciona enlaces a fuentes externas (CCAT)
- Explica la licencia y atribución

#### 2. **GreekWordList.js** (1,662,647 bytes - ~1.6 MB)
- Compilación masiva de palabras griegas del Nuevo Testamento y la Septuaginta
- Sirve como índice para acceder a diccionarios y léxicos relacionados
- Formato JSON/JavaScript para fácil integración en aplicaciones web
- Contiene campos detallados para cada palabra (lemma, strong, pos, src, def, deriv, v, l, m)

#### 3. **GreekWordList.md** (3,072 bytes)
- Documentación técnica completa de la Greek Word List
- Explica cada campo y su propósito
- Detalla los códigos de partes del discurso (Packard POS)
- Proporciona URLs para acceder a diccionarios externos (Perseus, Liddell & Scott, Middle-Liddell)

#### 4. **gntLookups.js** (215,692 bytes - ~216 KB)
- Mapa que relaciona los lemmas del MorphGNT con las claves de la Greek Word List
- Facilita la conversión entre diferentes sistemas de lematización
- Esencial para integrar datos del MorphGNT con la Greek Word List
- Basado en el proyecto MorphGNT (https://github.com/morphgnt/sblgnt/tree/tisch-merge)

#### 5. **gwl2AsLookups.js** (230,300 bytes - ~230 KB)
- Mapa que relaciona la Greek Word List con las claves del léxico Abbott-Smith
- Permite acceder al léxico Abbott-Smith desde la Greek Word List
- Basado en el proyecto Abbott-Smith (https://github.com/translatable-exegetical-tools/Abbott-Smith)
- Facilita el acceso a definiciones y análisis gramatical de Abbott-Smith

#### 6. **LxxFileNames.txt** (1,244 bytes)
- Lista separada por tabuladores que mapea los nombres de archivos CCAT a las abreviaturas SBL
- Utilizado en los archivos de lemmas de la Septuagint
- Esencial para la correspondencia entre sistemas de nomenclatura diferentes
- Formato: [nombre_archivo_CCAT]\t[abreviatura_SBL]

#### 7. **index.html** (2,981 bytes)
- Página de inicio del proyecto
- Interfaz web para acceder a los recursos
- Proporciona navegación a las diferentes herramientas y aplicaciones

---

### Directorios

#### **HomeFiles/** (9 items)
- Contiene los archivos para la página de inicio
- Implementa la aplicación de Greek Word List
- Permite buscar palabras en la lista y acceder a Perseus
- Agregado el 23 de agosto de 2019
- Incluye scripts, estilos y recursos necesarios para la aplicación web

#### **LxxLemmas/** (60 items - 60 archivos .js)
- Directorio con el trabajo de corrección y reestructuración de lemmas de la Septuaginta
- Contiene 60 archivos JavaScript, uno por cada libro de la Septuaginta
- Archivos nombrados según abreviaturas SBL (ej: Gen.js, Exod.js, Lev.js, etc.)
- Tiene su propio README con documentación específica

**Libros incluidos en LxxLemmas:**
- Libros del Pentateuco: Gen, Exod, Lev, Num, Deut
- Libros históricos: JoshA, JoshB, JudgA, JudgB, Ruth, 1Sam, 2Sam, 1Kgs, 2Kgs, 1Chr, 2Chr, Ezra, Neh, Esth
- Libros poéticos: Job, Ps, Prov, Eccl, Song
- Libros proféticos: Isa, Jer, Lam, Ezek, DanOG, DanTh, Hos, Joel, Amos, Obad, Jonah, Mic, Nah, Hab, Zeph, Hag, Zech, Mal
- Libros apócrifos/deuterocanónicos: 1Esd, 2Esd, TobBA, TobS, Jdt, Wis, Sir, Bar, 1Macc, 2Macc, 3Macc, 4Macc, 1Chr, 2Chr, Odes, PsSol, EpJer, SusOG, SusTh, BelOG, BelTh

**Estructura de archivos LxxLemmas:**
- Formato JSON estructurado para conformar a los archivos de texto de lxxmorph
- Cada verso es un array de objetos de palabras
- Cada objeto de palabra contiene campos "key" y "lemma"
- El índice del array corresponde al número de palabra en el verso menos 1
- Referencias en formato OSIS
- Incluye la clave del lemma en la Greek Word List para acceso a datos

**Trabajo realizado en LxxLemmas:**
- Comparación exhaustiva de lemmas para diferentes instancias de cada palabra
- Recombinación de lemmas divididos (split lemmas)
- Reconciliación de discrepancias entre lemmas para la misma palabra
- Corrección sistemática de errores de lematización
- Actualización para mantener consistencia en toda la Septuaginta

---

## Campos de la Greek Word List

### Descripción Detallada de Campos

#### **lemma**
- Forma lematizada adoptada para la lista
- Seleccionada después de comparar alternativas en:
  - Strong's Dictionary
  - Liddell & Scott (LSJ)
  - MorphGNT
  - Abbott-Smith
- Otras formas en la lista usan el campo "v" para referenciar el lemma primario

#### **strong**
- Número de Strong para palabras del Nuevo Testamento
- Sistema de numeración estándar para palabras griegas bíblicas
- Permite cruzar referencias con otros recursos basados en Strong

#### **pos** (Part of Speech)
- Parte del discurso usando códigos Packard:
  - **N**: Sustantivo (Noun)
  - **Np**: Sustantivo propio (Proper Noun)
  - **V**: Verbos (Verbs)
  - **A**: Adjetivo (Adjective)
  - **R**: Pronombres (Pronouns)
  - **C**: Conjunción (Conjunction)
  - **X**: Partícula (Particle)
  - **I**: Interjección (Interjection)
  - **M**: Número indeclinable (Indeclinable Number)
  - **P**: Preposición (Preposition)
  - **D**: Adverbio (Adverb)

#### **src**
- Fuentes de las que se deriva la palabra
- Principalmente para palabras del Nuevo Testamento
- Algunas palabras se agregaron a la Greek Word List como fuentes cuando no aparecen en las Escrituras

#### **def**
- Definiciones elegidas para traducción en el trabajo del autor
- Pueden ser útiles o no según el contexto
- Pueden descartarse voluntariamente
- Algunas definiciones son frescas y nuevas; otras son antiguas y obsoletas

#### **deriv**
- Derivados de la palabra
- Principalmente del léxico del Nuevo Testamento
- Corresponden aproximadamente a las fuentes listadas en el campo "src"

#### **v** (variant)
- Lista la clave para la forma primaria de la palabra
- Utilizado para evitar conflictos con múltiples formas de lemmas
- Permite mantener un solo lemma principal con variantes

#### **l** (Liddell & Scott lookup)
- Forma de búsqueda para el diccionario Liddell & Scott (LSJ)
- URL de acceso: `http://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A1999.04.0057%3Aentry%3D` + encodeURIComponent(word)
- Si la búsqueda falla, se puede usar la búsqueda de Perseus:
  `http://www.perseus.tufts.edu/hopper/resolveform?type=exact&lookup=` + encodeURIComponent(word) + `&lang=greek`
- "word" es el mismo texto, o la forma betacode del lemma cuando no hay campo "l" o "m"

#### **m** (Middle-Liddell lookup)
- Forma de búsqueda para el diccionario Middle-Liddell
- Utilizado cuando no hay entrada en LSJ
- URL de acceso: `http://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A1999.04.0058%3Aentry%3D` + encodeURIComponent(word)

---

## Sistema de Claves

### Claves Principales
- Las claves de la lista son las formas sin acentos
- Cuando es necesario distinguir palabras con la misma ortografía, se usan sufijos:
  - `.1`, `.2`, `.3`, etc.
- Solo hay 138 instancias donde esto es necesario
- Este sistema permite distinguir homógrafos

### Ejemplo de Estructura
```javascript
{
  "λογος": {
    "lemma": "λόγος",
    "strong": "G3056",
    "pos": "N",
    "src": ["NT"],
    "def": "word, saying",
    "deriv": ["λόγος", "λέγω"],
    "l": "lo/gos"
  },
  "λογος.1": {
    "lemma": "λόγος",
    "strong": "G3056",
    "pos": "N",
    "v": "λογος"
  }
}
```

---

## Integración con Recursos Externos

### MorphGNT
- Proyecto de morfología del Nuevo Testamento en griego
- gntLookups.js permite mapear lemmas MorphGNT a claves de Greek Word List
- Repositorio: https://github.com/morphgnt/sblgnt/tree/tisch-merge

### Abbott-Smith Lexicon
- Léxico griego del Nuevo Testamento
- gwl2AsLookups.js permite mapear Greek Word List a claves Abbott-Smith
- Repositorio: https://github.com/translatable-exegetical-tools/Abbott-Smith

### Perseus Digital Library
- Acceso a diccionarios clásicos griegos:
  - Liddell & Scott (LSJ): 1999.04.0057
  - Middle-Liddell: 1999.04.0058
- Los campos "l" y "m" proporcionan formas de búsqueda optimizadas

### CCAT (Center for Computer Analysis of Texts)
- Fuente de los textos de la Septuaginta
- Debido a la licencia restrictiva de CCAT, el texto actual debe descargarse de:
  http://ccat.sas.upenn.edu/gopher/text/religion/biblical/lxxmorph/

---

## Aplicación Web

### Greek Word List App
- Aplicación web para buscar palabras en la lista
- Permite acceder a diccionarios externos (Perseus)
- Implementada en el directorio HomeFiles
- Interfaz de usuario para explorar la Greek Word List
- Facilita el estudio y análisis léxico

### Funcionalidades
- Búsqueda de palabras griegas
- Visualización de lemmas y variantes
- Enlaces directos a diccionarios externos
- Exploración por libro de la Septuagint
- Acceso a información morfológica

---

## Flujo de Trabajo Típico

### 1. Para el Nuevo Testamento:
1. Obtener lemma del MorphGNT usando `gntLookups.js`
2. Buscar el lemma en `GreekWordList.js`
3. Acceder a definiciones y datos morfológicos
4. Usar `gwl2AsLookups.js` para acceder a Abbott-Smith si es necesario
5. Usar campos "l" o "m" para acceder a Perseus

### 2. Para la Septuagint:
1. Usar archivos en `LxxLemmas/` para obtener lemmas corregidos
2. Buscar el lemma en `GreekWordList.js`
3. Acceder a definiciones y datos morfológicos
4. Usar campos "l" o "m" para acceder a Perseus

### 3. Para estudio léxico:
1. Identificar la palabra de interés
2. Encontrar la clave correspondiente (sin acentos, con sufijo si es necesario)
3. Consultar todos los campos disponibles
4. Seguir enlaces a recursos externos
5. Usar campo "v" para encontrar la forma primaria si es una variante

---

## Consideraciones Técnicas

### Formato de Archivos
- JavaScript/JSON para fácil integración web
- UTF-8 para soporte completo de caracteres griegos
- Estructura optimizada para búsqueda rápida

### Codificación de Caracteres
- Texto griego con diacríticos completos
- Soporte para caracteres Unicode griegos
- Formatos de búsqueda optimizados (betacode cuando es necesario)

### Licencia y Uso
- Creative Commons Attribution 4.0 International
- Se requiere atribución a Open Scriptures Septuagint Project
- Uso libre para proyectos académicos y comerciales con atribución

---

## Archivos Relacionados

### Archivos de Mapeo
- **gntLookups.js**: MorphGNT → Greek Word List
- **gwl2AsLookups.js**: Greek Word List → Abbott-Smith
- **LxxFileNames.txt**: CCAT → SBL

### Archivos de Datos
- **GreekWordList.js**: Base de datos principal de palabras
- **LxxLemmas/**: Lemmas corregidos de la Septuagint por libro

### Archivos de Documentación
- **GreekWordList.md**: Documentación técnica de la word list
- **LxxLemmas/readme.md**: Documentación de lemmas de LXX
- **README.md**: Documentación general del proyecto

---

## Historial de Actualizaciones

### 23 de agosto de 2019
- Actualización del repositorio
- Adición de página de inicio
- Implementación de la aplicación Greek Word List
- Expansión del directorio HomeFiles

### 15 de agosto de 2016
- Versión inicial documentada
- Establecimiento de la estructura base
- Creación de la Greek Word List

### 31 de mayo de 2016
- Trabajo significativo en LxxLemmas
- Corrección y reestructuración de lemmas
- Recombinación de lemmas divididos
- Reconciliación de discrepancias

---

## Casos de Uso

### Para Desarrolladores
- Integración de léxicos griegos en aplicaciones web
- Creación de herramientas de estudio bíblico
- Análisis morfológico automático
- Sistemas de búsqueda semántica

### Para Estudiantes e Investigadores
- Acceso rápido a definiciones de palabras
- Cruzar referencias entre diferentes léxicos
- Estudio de etimología y morfología
- Análisis de uso de palabras en diferentes contextos

### Para Traductores
- Consulta de significados y matices
- Acceso a diccionarios especializados
- Comparación de traducciones
- Análisis de variantes textuales

---

## Limitaciones y Consideraciones

### Licencia CCAT
- El texto actual de la Septuagint no está incluido debido a restricciones de licencia
- Debe descargarse directamente del sitio de CCAT
- Esto afecta la integración completa con los lemmas

### Cobertura
- Enfocado principalmente en Nuevo Testamento y Septuagint
- Puede no cubrir todos los textos griegos bíblicos
- Algunas palabras pueden tener datos incompletos

### Mantenimiento
- Requiere actualización periódica para mantener correspondencia con proyectos externos
- Los lemmas de LXX pueden necesitar correcciones adicionales
- Las definiciones personales pueden no ser universalmente aplicables

---

## Conclusión

**GreekResources** es un proyecto integral que proporciona infraestructura esencial para el trabajo con textos griegos bíblicos. Su combinación de datos estructurados, herramientas de mapeo y documentación técnica lo convierte en un recurso invaluable para desarrolladores, investigadores y estudiantes del griego bíblico. La integración con recursos externos como Perseus, MorphGNT y Abbott-Smith amplía significativamente su utilidad y alcance.
