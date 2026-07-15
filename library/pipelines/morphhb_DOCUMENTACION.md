# Documentación Detallada - morphhb (Open Scriptures Hebrew Bible)

## Descripción General

**morphhb** (Open Scriptures Hebrew Bible) es un proyecto dedicado al análisis del hebreo bíblico mediante lematización y morfología. El proyecto utiliza marcado OSIS XML para proporcionar atributos de lema para la mayoría de las palabras (usando una ampliación de los números de Strong) y está en proceso de agregar atributos de morfología. Los archivos de datos se encuentran en el directorio `wlc`.

**Licencia de datos:** Creative Commons Attribution 4.0 International  
**Licencia del texto:** Public Domain (texto del WLC)  
**Atribución requerida:** Open Scriptures Hebrew Bible Project  
**Última actualización:** 27 de enero de 2017

---

## Estructura del Proyecto

### Archivos Principales

#### 1. **index.js** (9,850,045 bytes - ~9.9 MB)
- Módulo JavaScript principal publicado en npm
- Contiene la morfología completa del hebreo bíblico
- Formato lightweight optimizado para uso web
- Estructura jerárquica: libro → capítulo → verso → palabra

**Estructura de datos:**
```javascript
{
  "Genesis": [
    [  // Capítulo 1
      [  // Verso 1
        ["palabra", "lemma", "morfología"],  // Palabra 1
        ["palabra", "lemma", "morfología"]   // Palabra 2
      ]
    ]
  ]
}
```

**Formato detallado:**
- Cada libro es un par clave-valor en el objeto
- La clave es el nombre del libro en inglés
- El valor es un array de capítulos
- Cada capítulo es un array de versículos
- Cada versículo es un array de palabras
- Cada palabra es un array de 3 elementos:
  1. **wordString**: La palabra hebrea en texto
  2. **lemma**: El lema (generalmente número de Strong)
  3. **morphology**: Código de morfología

**Paquete npm:**
- Nombre: `morphhb`
- Versión: 2.0.2
- Repositorio: https://github.com/openscriptures/morphhb
- Publicado en: https://www.npmjs.com/package/morphhb

---

#### 2. **README.md** (5,027 bytes - ~5 KB)
- Documentación principal del proyecto
- Explica el propósito y estructura
- Detalla los atributos de las etiquetas de palabras
- Describe recursos adicionales
- Proporciona instrucciones para usar los scripts de conversión

---

#### 3. **index.html** (4,834 bytes - ~4.8 KB)
- Página de inicio simple del proyecto
- Interfaz web para acceder a los recursos
- Enlace al sitio web: http://openscriptures.github.io/morphhb/

---

#### 4. **package.json** (519 bytes)
- Configuración del paquete npm
```json
{
  "name": "morphhb",
  "version": "2.0.2",
  "description": "Morphology of the Hebrew Bible",
  "main": "index.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  "repository": {
    "type": "git",
    "url": "git+https://github.com/openscriptures/morphhb.git"
  },
  "keywords": [
    "bible",
    "hebrew"
  ],
  "author": "scruffian",
  "bugs": {
    "url": "https://github.com/openscriptures/morphhb/issues"
  },
  "homepage": "https://github.com/openscriptures/morphhb#readme"
}
```

---

#### 5. **LICENSE.md** (1,476 bytes - ~1.5 KB)
- Licencia del proyecto
- Detalla los términos de uso para datos y texto
- Especifica requisitos de atribución

---

### Scripts de Conversión

#### **morphhbXML-to-JSON.pl** (6,906 bytes - ~6.9 KB)
Script en Perl que genera la versión JSON de la morfología publicada en npm.

**Dependencias de Perl:**
```perl
use strict;
use warnings;
use utf8;
use open ':encoding(utf8)';
use Algorithm::Diff;
use Unicode::Normalize qw(decompose NFC);
use Data::Dumper qw(Dumper);
use JSON;
use XML::LibXML;
use XML::LibXML::XPathContext;
use Clone qw(clone);
use Hash::Merge qw(merge);
```

**Opciones de línea de comandos:**
- `--stripPointing`: Elimina todos los caracteres no-alfabéticos del hebreo (puntuación vocálica y signos diacríticos que son adiciones posteriores en la historia del texto)
- `--removeLemmaTypes`: Algunos números de Strong tienen un tipo adicional en forma de letra. Esta opción los elimina porque no están implementados en el diccionario de Strong
- `--prefixLemmasWithH`: Para diferenciar números de Strong hebreos de los griegos, añade una 'H' al inicio
- `--remapVerses`: La versificación en biblias hebreas e inglesas es diferente. Esta opción mapea los versículos hebreos a los ingleses

**Ejecución:**
```bash
perl morphhbXML-to-JSON.pl --stripPointing --removeLemmaTypes --prefixLemmasWithH --remapVerses
```

**Funciones principales:**
1. **getBookData(filename)**: 
   - Carga archivo XML usando XML::LibXML
   - Registra namespace OSIS
   - Extrae capítulos, versículos y palabras
   - Procesa atributos de lemma y morph
   - Aplica transformaciones según opciones

2. **prefixLemmasWithH(lemmaString)**:
   - Divide lemmas por '/'
   - Prefija cada lemma con 'H'
   - Vuelve a unir con '/'

3. **removeLemmaTypes(string)**:
   - Elimina tipos de lemma (a, b, c, d, e, f)
   - Elimina símbolos '+'
   - Usa expresiones regulares

4. **stripPointing(string)**:
   - Elimina caracteres Unicode hebreos de puntuación
   - Rangos eliminados:
     - \x{0590}-\x{05AF}: Puntuación hebrea
     - \x{05BD}: Punto medial
     - \x{05B0}-\x{05BB}: Puntos vocálicos
     - \x{05BC}: Dagesh
     - \x{05C1}: Shin dot
     - \x{05C2}: Sin dot
     - \x{05C4}, \x{05C5}: Otros diacríticos

5. **Remapeo de versículos**:
   - Carga VerseMap.xml
   - Mapea versículos WLC a versículos KJV
   - Maneja casos especiales (Salmos, Reyes, Isaías)
   - Usa Algorithm::Diff y Hash::Merge para combinaciones complejas

**Correcciones manuales de versículos parciales:**
```perl
# I Kings 17:32-33
$remapped{'I Kings'}[17][32] = merge($hebrew{'I Kings'}[17][32], $hebrew{'I Kings'}[17][33]);
splice($remapped{'I Kings'}[17][32], 19, 25);
splice($remapped{'I Kings'}[17][33], 0, 10);

# I Kings 19:1-2
$remapped{'I Kings'}[19][1] = merge($hebrew{'I Kings'}[19][1], $hebrew{'I Kings'}[19][2]);
splice($remapped{'I Kings'}[19][1], 13, 21);
splice($remapped{'I Kings'}[19][2], 0, 6);

# I Kings 21:20-21
splice($remapped{'I Kings'}[21][20], 8, 11);
$remapped{'I Kings'}[21][21] = merge($hebrew{'I Kings'}[21][20], $hebrew{'I Kings'}[21][21]);
splice($remapped{'I Kings'}[21][21], 0, 8);

# I Kings 21:42-43
$remapped{'I Kings'}[21][42] = merge($hebrew{'I Kings'}[21][42], $hebrew{'I Kings'}[21][43]);

# Isaiah 63:0 (desde 62:18)
$remapped{'Isaiah'}[63][0] = $hebrew{'Isaiah'}[62][18];
splice($remapped{'Isaiah'}[62][18], 8, 15);
splice($remapped{'Isaiah'}[63][0], 0, 8);

# Psalms 12:4-5
$remapped{'Psalms'}[12][4] = $hebrew{'Psalms'}[12][5];
splice($remapped{'Psalms'}[12][4], 6, 10);
splice($remapped{'Psalms'}[12][5], 0, 6);
```

**Salida:**
- Genera archivo `index.js`
- Formato: `var morphhb={JSON};module.exports=morphhb;`
- Aplica normalización NFC (Unicode Normalization Form C)
- Añade saltos de línea después de cada coma para legibilidad

---

#### **morphhbXML-to-JSON.py** (9,543 bytes - ~9.5 KB)
Script en Python alternativo para transformar los datos en un archivo JSON.

**Dependencias de Python:**
```python
import re
import copy
import sys
import getopt
import json
import os
from xml.etree import ElementTree as ET
```

**Opciones de línea de comandos:**
- `--stripPointing`: Elimina puntuación hebrea
- `--removeLemmaTypes`: Elimina tipos de lemma
- `--stripHFromMorph`: Elimina 'H' del prefijo de morfología
- `--prefixLemmasWithH`: Prefija lemmas con 'H'
- `--remapVerses`: Remapea versículos hebreos a ingleses
- `--splitByBook`: Crea un archivo JSON por libro (opción adicional al script Perl)

**Ejecución:**
```bash
python3 morphhbXML-to-JSON.py --stripPointing --removeLemmaTypes --stripHFromMorph --prefixLemmasWithH --remapVerses --splitByBook
```

**Funciones principales:**

1. **getBookData(filename)**:
   - Parsea XML usando ElementTree
   - Define namespace OSIS
   - Extrae estructura jerárquica
   - Aplica transformaciones según opciones

2. **prefixLemmasWithHFunc(lemmaString)**:
   - Divide lemmas por '/'
   - Prefija con 'H'
   - Vuelve a unir

3. **stripHFromMorphFunc(string)**:
   - Elimina 'H' del inicio si está presente
   - Usado para limpiar códigos de morfología

4. **removeLemmaTypesFunc(string)**:
   - Usa regex para eliminar tipos
   - Patrón: `r" [abcdef]|\+"`

5. **stripPointingFunc(string)**:
   - Elimina caracteres Unicode de puntuación hebrea
   - Rango: `[\u0591-\u05c7]`

6. **getCommandOptions(argv)**:
   - Procesa argumentos de línea de comandos
   - Establece variables globales según opciones

7. **main()**:
   - Itera sobre todos los libros
   - Carga datos de cada archivo XML
   - Aplica remapeo de versículos si es necesario
   - Realiza correcciones manuales de versículos parciales
   - Genera salida JSON

**Diferencias con script Perl:**
- Opción adicional `--splitByBook`
- Genera archivos separados por libro en directorio `./json/`
- Usa copy.deepcopy en lugar de Clone
- Manejo diferente de arrays para correcciones manuales

**Salida con --splitByBook:**
```python
if splitByBook:
    output_dir = os.path.join('./json', name)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    for book in final:
        target_file = os.path.join(output_dir, book.replace(" ", "").lower)
        with open(target_file + '.json', 'w', encoding='utf8') as f:
            json.dump(final[book], f, ensure_ascii=False)
```

**Correcciones manuales en Python:**
```python
# I Kings 17:32-33
remapped['I Kings'][17][32] = hebrew['I Kings'][17][32] + hebrew['I Kings'][17][33]
remapped['I Kings'][17][32][19:43] = []
remapped['I Kings'][17][33][0:10] = []

# I Kings 19:1-2
remapped['I Kings'][19][1] = hebrew['I Kings'][19][1] + hebrew['I Kings'][19][2]
remapped['I Kings'][19][1][13:34] = []
remapped['I Kings'][19][2][0:6] = []

# I Kings 21:20-21
remapped['I Kings'][21][20][8:19] = []
remapped['I Kings'][21][21] = hebrew['I Kings'][21][20] + hebrew['I Kings'][21][21]
remapped['I Kings'][21][21][0:8] = []

# I Kings 21:42-43
remapped['I Kings'][21][42] = hebrew['I Kings'][21][42] + hebrew['I Kings'][21][43]

# Isaiah 63:0 (desde 62:18)
remapped['Isaiah'][63][0] = hebrew['Isaiah'][62][18].copy()
remapped['Isaiah'][62][18][8:23] = []
remapped['Isaiah'][63][0][0:8] = []

# Psalms 12:4-5
remapped['Psalms'][12][4] = hebrew['Psalms'][12][4].copy()
remapped['Psalms'].append([])
remapped['Psalms'][12][5] = hebrew['Psalms'][12][4].copy()
remapped['Psalms'][12][4][6:16] = []
remapped['Psalms'][12][5][0:6] = []
```

---

### Archivos de Configuración Docker

#### **Dockerfile** (139 bytes)
```dockerfile
FROM python:3
WORKDIR /var/app
COPY . .
CMD ["python3", "morphhbXML-to-JSON.py"]
```

**Uso:**
```bash
docker build . -t local/morphhb
docker run -it -v `pwd`:/var/app local/morphhb
```

#### **.dockerignore** (102 bytes)
- Especifica archivos a ignorar en el build de Docker
- Típicamente excluye `.git`, `node_modules`, etc.

#### **.gitignore** (213 bytes)
- Especifica archivos a ignorar en Git
- Incluye archivos generados, dependencias, etc.

---

### Directorio **wlc/** (40 archivos XML + 1 archivo de mapeo)

Contiene los archivos XML del Westminster Leningrad Codex (WLC) con marcado OSIS.

#### Archivos de Libros (39 archivos XML)
Cada libro de la Biblia hebrea tiene su propio archivo XML con la estructura OSIS.

**Lista de libros:**
- **Pentateuco**: Gen.xml, Exod.xml, Lev.xml, Num.xml, Deut.xml
- **Libros Históricos**: Josh.xml, Judg.xml, Ruth.xml, 1Sam.xml, 2Sam.xml, 1Kgs.xml, 2Kgs.xml, 1Chr.xml, 2Chr.xml, Ezra.xml, Neh.xml, Esth.xml
- **Libros Poéticos**: Job.xml, Ps.xml, Prov.xml, Eccl.xml, Song.xml
- **Profetas Mayores**: Isa.xml, Jer.xml, Ezek.xml, Dan.xml
- **Profetas Menores**: Hos.xml, Joel.xml, Amos.xml, Obad.xml, Jonah.xml, Mic.xml, Nah.xml, Hab.xml, Zeph.xml, Hag.xml, Zech.xml, Mal.xml
- **Lamentaciones**: Lam.xml

**Tamaños aproximados:**
- Gen.xml: ~1.86 MB
- Ps.xml: ~1.93 MB
- Jer.xml: ~1.98 MB
- Isa.xml: ~1.55 MB
- Ezek.xml: ~1.72 MB
- Exod.xml: ~1.52 MB
- Num.xml: ~1.50 MB
- Deut.xml: ~1.32 MB
- Lev.xml: ~1.09 MB
- Otros libros: varían entre ~44 KB (Obad.xml) y ~1.22 MB (2Chr.xml)

#### VerseMap.xml (106,885 bytes - ~107 KB)
- Archivo de mapeo de versículos
- Mapea versículos WLC a versículos KJV
- Namespace: `http://www.APTBibleTools.com/namespace`
- Estructura:
```xml
<vm:book>
  <vm:verse type="full|partial" wlc="libro.capítulo.verso" kjv="libro.capítulo.verso"/>
</vm:book>
```

**Tipos de mapeo:**
- `type="full"`: Versículo completo que se mueve
- `type="partial"`: Versículo parcial (manejado manualmente en scripts)

---

### Directorio **HomeFiles/** (12 items)
- Archivos para la página de inicio del proyecto
- Recursos para la interfaz web
- Documentación y assets

---

### Directorio **OSHB Graphics/** (10 items)
- Gráficos del logo OSHB
- Recursos para acreditar o enlazar a los recursos
- Incluye readme con más detalles

---

### Directorio **MAPM/** (2 items)
- Trabajo con Miqra according to the Mesorah
- Cooperación con Rabbi Kadish
- Comparación con OSHB
- Nota: El MAPM ha progresado, los archivos pueden no estar actualizados

**Propósito:**
- Comparación textual
- Validación de lematización
- Análisis de variantes

---

### Directorio **WlcWordList/** (4 items)
- Lista de palabras del WLC
- Datos estadísticos sobre frecuencia
- Herramientas de análisis léxico

---

### Directorio **structure/** (18 items)
- Demo de OSHB Verse
- Muestra versículos de la Biblia hebrea divididos por jerarquía de cantilación
- Implementación simple usando atributos `n`
- Propósito: grabar y editar divisiones de cantilación

**Jerarquía de cantilación:**
- Nivel de verso
- Nivel de cláusula
- Nivel de frase
- Nivel de palabra

---

### Directorio **parsing/** (3 items)
- Herramientas de análisis morfológico
- Scripts para procesar datos
- Utilidades de parsing

---

### Directorio **read/** (19 items)
- Herramientas de lectura
- Scripts para importar datos
- Utilidades de procesamiento

---

### Directorio **oxlos-import/** (6 items)
- Herramientas de importación desde oxlos
- Scripts de migración de datos
- Utilidades de conversión

---

## Atributos de Etiquetas de Palabras

Cada etiqueta de palabra (`<w>`) en los archivos XML contiene tres atributos principales:

### 1. **lemma**
- **Formato**: `c/m/6529` (ejemplo)
- **Descripción**: Lema de la palabra, generalmente usando números de Strong augmentados
- **Componentes**:
  - Puede ser un solo número: `6529`
  - Puede tener tipo: `6529 a` (eliminado con --removeLemmaTypes)
  - Puede tener múltiples lemmas: `c/m/6529` (separados por '/')
- **Uso**: Identificación de la forma base de la palabra para búsqueda en léxicos

### 2. **morph**
- **Formato**: `HC/R/Ncmsc` (ejemplo)
- **Descripción**: Código de morfología que describe las características gramaticales
- **Componentes típicos**:
  - **H**: Prefijo hebreo (puede eliminarse con --stripHFromMorph)
  - **C**: Código de categoría gramatical
  - **R**: Código de raíz o stem
  - **Ncmsc**: Detalles morfológicos específicos
- **Sistema**: Basado en estándares de morfología hebrea

### 3. **id**
- **Formato**: `018xz` (ejemplo)
- **Descripción**: ID único e inmutable para cada palabra en la Biblia hebrea
- **Estructura**:
  - **Primeros dos dígitos**: Número del libro según KJV
  - **Últimos tres caracteres**: Aleatorios (para unicidad)
- **Propósito**:
  1. **Asociación de datos**: Permite a software asociar fácilmente otros datos con palabras específicas
  2. **Crítica textual**: Facilita comparación entre códices diferentes
     - Otro códice hebreo puede usar los mismos IDs donde las palabras coinciden
     - Crea nuevos IDs donde se encuentran palabras nuevas
     - El software puede resaltar discrepancias y mantener asociaciones de datos donde las palabras son consistentes

**Ejemplo de IDs:**
- `01001`: Primera palabra de Génesis (libro 01)
- `02015`: Palabra 15 de Éxodo (libro 02)
- `019xz`: Palabra en libro 19 (Salmos)

---

## Normalización del Hebreo

### El Problema de la Normalización

Según el **SBL Hebrew User Manual** (sección "The normalisation issue", pp. 8 ff):

> "Normalización es un proceso por el cual secuencias de caracteres en texto que pueden ser codificadas de diversas formas pero son _semánticamente idénticas_ son tratadas como codificadas idénticamente."

### Advertencias del Manual SBL
- El manual advierte sobre problemas con la normalización NFC
- Experiencias con texto MAPM de WikiSource revelaron problemas
- Algunas secuencias de caracteres pueden comportarse diferente después de normalización

### Recomendación del Proyecto
- **EVITAR la normalización NFC** en cualquier uso del OSHB
- Mantener la codificación original de los caracteres
- Preservar la integridad del texto tal como está en los archivos fuente

### Implementación en Scripts
- El script Perl usa `NFC` antes de generar JSON (línea 213)
- Esto puede ser problemático según las advertencias
- Los usuarios deben ser conscientes de esta decisión de diseño

---

## Mapeo de Versículos

### Diferencia de Versificación
- La versificación en biblias hebreas (WLC) e inglesas (KJV) es diferente
- Algunos versículos están divididos o combinados
- Otros están en posiciones diferentes

### Proceso de Remapeo

#### 1. Carga del VerseMap.xml
```python
filename = 'wlc/VerseMap.xml'
tree = ET.parse(filename)
namespaces = {'vm': 'http://www.APTBibleTools.com/namespace'}
books = tree.getroot().findall('.//vm:book', namespaces)
```

#### 2. Procesamiento de versículos
```python
for book in books:
    verses = book.findall('.//vm:verse', namespaces)
    for verse in verses:
        if verse.attrib['type'] == 'full':
            wlcRef = verse.attrib['wlc']  # Ej: "Gen.1.1"
            kjvRef = verse.attrib['kjv']  # Ej: "Gen.1.1"
            
            # Parsear referencias
            wlcVerseArray = wlcRef.split('.')
            kjvVerseArray = kjvRef.split('.')
            
            # Convertir a índices (0-based)
            kjvChapter = int(kjvVerseArray[1]) - 1
            kjvVerse = int(kjvVerseArray[2]) - 1
            wlcChapter = int(wlcVerseArray[1]) - 1
            wlcVerse = int(wlcVerseArray[2]) - 1
```

#### 3. Movimiento de datos
```python
# Mover versículo WLC a posición KJV
remapped[kjvBook][kjvChapter][kjvVerse] = wlcData.copy()

# Eliminar de posición original si es necesario
if wlcChapter < kjvChapter or (wlcChapter == kjvChapter and wlcVerse > kjvVerse):
    remapped[wlcBook][wlcChapter][wlcVerse] = []
```

#### 4. Limpieza de entradas vacías
```python
# Eliminar entradas vacías después del remapeo
verses.reverse()
for verse in verses:
    if verse.attrib['type'] == 'full':
        wlcRef = verse.attrib['wlc']
        wlcVerseArray = wlcRef.split('.')
        wlcBook = bookNameData[wlcVerseArray[0]]
        wlcChapter = int(wlcVerseArray[1]) - 1
        wlcVerse = int(wlcVerseArray[2]) - 1
        
        if len(remapped[wlcBook][wlcChapter][wlcVerse]) == 0:
            del remapped[wlcBook][wlcChapter][wlcVerse]
```

### Casos Especiales Manejados Manualmente

#### Salmos 12:4-5
- Los salmos a veces tienen versículos que se dividen o combinan
- Requiere manejo especial para mantener la integridad del texto

#### Reyes 17:32-33, 19:1-2, 21:20-21, 21:42-43
- Versículos parciales que necesitan combinación
- Uso de merge para combinar datos
- Splice para eliminar palabras específicas

#### Isaías 63:0 (desde 62:18)
- Versículo que se mueve entre capítulos
- Requiere preservación de contexto

---

## Uso con Docker

### Construcción de Imagen
```bash
docker build . -t local/morphhb
```

### Ejecución del Contenedor
```bash
docker run -it -v `pwd`:/var/app local/morphhb
```

### Ventajas de Docker
- Entorno Python 3 consistente
- Aislamiento de dependencias
- Reproducibilidad del build
- Facilita CI/CD

---

## Flujo de Trabajo Completo

### 1. Desde XML hasta JSON (Perl)
```bash
# Opción completa
perl morphhbXML-to-JSON.pl --stripPointing --removeLemmaTypes --prefixLemmasWithH --remapVerses

# Genera index.js con:
# - Puntuación eliminada
# - Tipos de lemma eliminados
# - Lemmas prefijados con 'H'
# - Versículos remapeados a KJV
```

### 2. Desde XML hasta JSON (Python)
```bash
# Opción con split por libro
python3 morphhbXML-to-JSON.py --stripPointing --removeLemmaTypes --prefixLemmasWithH --remapVerses --splitByBook

# Genera:
# ./json/remapped/genesis.json
# ./json/remapped/exodus.json
# ./json/remapped/leviticus.json
# ... (un archivo por libro)
```

### 3. Con Docker
```bash
# Build
docker build . -t local/morphhb

# Run
docker run -it -v `pwd`:/var/app local/morphhb python3 morphhbXML-to-JSON.py --remapVerses
```

---

## Integración con Otros Proyectos

### Open Scriptures Hebrew Bible Project
- Parte del ecosistema Open Scriptures
- Compatible con otros recursos de OSHB
- Comparte estándares y formatos

### HebrewLexicon
- Los lemmas (números de Strong) pueden usarse con HebrewLexicon
- Integración con Brown-Driver-Briggs y Strong's Dictionary
- Referencias cruzadas posibles

### GreekResources
- Estructura similar para datos griegos
- Mismos principios de lematización
- Complementario para estudio bíblico completo

---

## Consideraciones Técnicas

### Codificación de Caracteres
- UTF-8 para todos los archivos
- Soporte completo para Unicode hebreo
- Rangos Unicode: U+0590 a U+05FF (hebreo)

### Tamaño de Datos
- index.js: ~9.9 MB (completo)
- XMLs WLC: ~40-50 MB total
- JSON generado: similar tamaño dependiendo de opciones

### Rendimiento
- Estructura jerárquica optimizada para acceso rápido
- Índices por libro, capítulo, verso
- Búsqueda por ID de palabra eficiente

---

## Casos de Uso

### Para Desarrolladores Web
```javascript
const morphhb = require('morphhb');

// Acceder a Génesis 1:1
const genesis = morphhb['Genesis'];
const chapter1 = genesis[0];
const verse1 = chapter1[0];

// Primera palabra: ["בְּרֵאשִׁית", "H7225", "HR/Ncfsc"]
const firstWord = verse1[0];
console.log(firstWord[0]); // "בְּרֵאשִׁית"
console.log(firstWord[1]); // "H7225"
console.log(firstWord[2]); // "HR/Ncfsc"
```

### Para Estudiantes de Hebreo
- Acceso a lemas para búsqueda en léxicos
- Análisis morfológico de cada palabra
- Estudio de variaciones textuales
- Comparación entre traducciones

### Para Traductores
- Identificación precisa de lemas
- Análisis gramatical detallado
- Referencias a números de Strong
- Contexto morfológico completo

### Para Investigadores
- Análisis de frecuencia de palabras
- Estudios de sintaxis
- Comparación de códices
- Crítica textual

---

## Limitaciones y Consideraciones

### Cobertura de Morfología
- La mayoría de las palabras tienen lemmas
- La morfología está en proceso de agregarse
- No todas las palabras tienen datos morfológicos completos

### Normalización
- El script Perl usa NFC (potencialmente problemático)
- Los usuarios deben ser conscientes de esto
- Se recomienda evitar NFC según SBL Hebrew User Manual

### Versificación
- El remapeo es complejo
- Algunos casos requieren manejo manual
- Puede no ser perfecto para todos los usos

### Tamaño
- El dataset completo es grande (~10 MB)
- Puede ser pesado para aplicaciones móviles
- La opción --splitByBook ayuda con esto

---

## Mantenimiento y Actualizaciones

### Proceso de Actualización
1. Actualizar archivos XML en wlc/
2. Correr scripts de conversión
3. Publicar nueva versión en npm
4. Actualizar documentación

### Contribuciones
- Proyecto open source
- Acepta contribuciones de la comunidad
- Repositorio: https://github.com/openscriptures/morphhb

---

## Recursos Externos

### Enlaces
- Sitio web: http://openscriptures.github.io/morphhb/
- Repositorio: https://github.com/openscriptures/morphhb
- NPM: https://www.npmjs.com/package/morphhb
- OSIS: http://bibletechnologies.net/

### Documentación Relacionada
- SBL Hebrew User Manual: http://www.sbl-site.org/Fonts/SBLHebrewUserManual1.5x.pdf
- Miqra according to the Mesorah: https://he.wikisource.org/wiki/משתמש:Dovi/מקרא_על_פי_המסורה

---

## Conclusión

**morphhb** es un proyecto integral que proporciona datos morfológicos y lematizados del hebreo bíblico en formatos accesibles (XML y JSON). Su diseño modular, scripts de conversión flexibles y publicación en npm lo hacen accesible para una amplia gama de aplicaciones. La atención a detalles como el sistema de IDs únicos, el remapeo de versículos y las opciones de transformación demuestran un enfoque cuidadoso y práctico para las necesidades reales de usuarios y desarrolladores. Aunque la morfología aún está en proceso de completarse, el proyecto ya proporciona una base sólida para el estudio y análisis del hebreo bíblico.
