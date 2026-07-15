# Documentación Detallada - Strong's Dictionaries

## Descripción General

**Strong's Dictionaries** es un proyecto que proporciona los diccionarios de hebreo y griego de Strong's Exhaustive Concordance en formatos estructurados (XML, JSON, JavaScript). El proyecto convierte los diccionarios originales de James Strong (1890) en formatos modernos accesibles programáticamente, facilitando su integración en aplicaciones web y herramientas de estudio bíblico.

**Versión:** 1.0.2  
**Autor:** Ben Dwyer <ben@scruffian.com>  
**Licencia:** GPL 3.0 / MIT License (para la edición corregida)  
**Repositorio:** https://github.com/openscriptures/strongs  
**NPM:** https://www.npmjs.com/package/strongs

---

## Estructura del Proyecto

### Archivos Principales

#### 1. **package.json** (536 bytes)
Configuración del paquete npm:
```json
{
  "name": "strongs",
  "version": "1.0.2",
  "description": "Strong's Dictionaries of Hebrew and Greek",
  "main": "index.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  "repository": {
    "type": "git",
    "url": "git+https://github.com/openscriptures/strongs.git"
  },
  "keywords": ["bible"],
  "author": "Ben Dwyer <ben@scruffian.com>",
  "bugs": {
    "url": "https://github.com/openscriptures/strongs/issues"
  },
  "homepage": "https://github.com/openscriptures/strongs#readme"
}
```

---

#### 2. **index.js** (174 bytes)
Punto de entrada principal del módulo npm:
```javascript
var hebrew = require('./hebrew/strongs-hebrew-dictionary.js'),
    greek = require('./greek/strongs-greek-dictionary.js');

module.exports = Object.assign( {}, hebrew, greek );
```

**Función:**
- Carga ambos diccionarios (hebreo y griego)
- Combina los objetos en uno solo usando `Object.assign()`
- Exporta el objeto combinado como módulo
- Permite acceso a ambos diccionarios desde un solo import

**Uso:**
```javascript
const strongs = require('strongs');
// Acceso a diccionario hebreo: strongs['H1']
// Acceso a diccionario griego: strongs['G1']
```

---

#### 3. **build.pl** (18,296 bytes - ~18 KB)
Script principal en Perl para construir el diccionario unificado XML de Strong's.

**Autor:** Weston Ruter  
**Licencia:** GPL 3.0  
**Propósito:** Convertir archivos .dat originales a formato XHTML unificado

**Dependencias de Perl:**
```perl
use strict;
use warnings;
use utf8;
use Data::Dumper;
use open ':encoding(utf8)';
use XML::LibXML;
```

**Opciones de línea de comandos:**
- `--correct` o `-c`: Aplica parches manuales (actualmente solo imprime mensaje)

**Códigos de idioma:**
```perl
my $hebrew = 'hbo';  # Hebrew Bible (Biblical Hebrew)
my $greek = 'grc';   # Greek (Ancient)
my $aramaic = 'oar'; # Old Aramaic
```

**Flujo de ejecución:**

1. **Carga de datos:**
```perl
open HE, "<:encoding(Latin-1)", "./strongshebrew.dat"
   or die "Unable to load Hebrew";
open GR, "<:encoding(utf8)", "./strongsgreek.dat"
   or die "Unable to load Greek";
```

2. **Parseo de archivos:**
   - `parseStrongsFile(*HE, 'ot')`: Procesa diccionario hebreo (Antiguo Testamento)
   - `parseStrongsFile(*GR, 'nt')`: Procesa diccionario griego (Nuevo Testamento)

3. **Procesamiento de cada entrada:**
   - Detecta número de Strong con regex `/^\\(\d+)/`
   - Salta entradas no usadas (`Not Used`)
   - Extrae definiciones, lemmas, pronunciaciones
   - Procesa referencias cruzadas (`see HEBREW for`, `see GREEK for`)

4. **Marcado de palabras:**
   - Usa regex complejo para identificar palabras originales
   - Agrega marcado XML con atributos de idioma y transliteración
   - Detecta contexto (aramaico, hebreo, griego)
   - Marca palabras en latín con `xml:lang="lat"`

5. **Referencias cruzadas:**
   - Extrae referencias `see HEBREW for XXXX` y `see GREEK for XXXX`
   - Almacena en hash `%see` para evitar duplicados
   - Busca números de Strong en definiciones para crear enlaces automáticos

6. **Generación de salida XHTML:**
   - Crea estructura HTML5 con secciones para OT (Hebrew) y NT (Greek)
   - Aplica estilos CSS para diferenciar idiomas por color
   - Genera lista ordenada con cada entrada
   - Reemplaza números con enlaces a otras entradas
   - Convierte marcado bbCode `[i]`, `[a]`, `[span]` a HTML

**Estilos CSS generados:**
```css
:lang(hbo) { background-color:LightYellow; }
:lang(oar) { background-color:LavenderBlush; }
:lang(grc) { background-color:Honeydew; }
:lang(lat) { background-color:Azure; }
li:target {
    padding:5px;
    background-color:#eee;
    border:solid 1px #DDD;
}
```

**Salida:** `strongs-dictionary.xhtml` (4,252,754 bytes - ~4.3 MB)

**Funciones auxiliares:**
- `trim()`: Elimina espacios en blanco y normaliza espacios
- `htmlspecialchars()`: Escapa caracteres HTML
- `myChomp()`: Elimina saltos de línea

**Manejo de casos especiales:**
- Palabras latinas específicas (assarius, Fortunatus, Appius, Augustus, Gaius, Gallio, etc.)
- Referencias cruzadas entre hebreo y griego
- Entradas con múltiples lemmas
- Definiciones con pronunciaciones alternativas

---

#### 4. **strongs-dictionary.xhtml** (4,252,754 bytes - ~4.3 MB)
Archivo XHTML generado que contiene el diccionario unificado de hebreo y griego.

**Estructura:**
```xml
<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html dir="ltr" xml:lang="en" xmlns="http://www.w3.org/1999/xhtml">
<head>
    <title>Unified Strong's Dictionaries of Hebrew and Greek in XML</title>
    <style>/* estilos CSS */</style>
</head>
<body>
    <h1>Unified Strong's Dictionaries of <a href="#ot">Hebrew</a> and <a href="#nt">Greek</a></h1>
    <section id='ot'>
        <h2>Hebrew</h2>
        <ol>
            <li value='1' id='ot:1'>...contenido...</li>
            <!-- más entradas hebreas -->
        </ol>
    </section>
    <section id='nt'>
        <h2>Greek</h2>
        <ol>
            <li value='1' id='nt:1'>...contenido...</li>
            <!-- más entradas griegas -->
        </ol>
    </section>
    <hr />
    <address>Copyright © 2008, Open Scriptures. GPL 3.0 License.</address>
</body>
</html>
```

**Características:**
- Formato XHTML5 válido
- Secciones separadas para hebreo (OT) y griego (NT)
- Cada entrada en `<li>` con `value` (número Strong) y `id` (referencia)
- Palabras originales marcadas con `<i xml:lang="...">`
- Referencias cruzadas como enlaces `<a href="#ot:123">`
- Colores de fondo diferenciados por idioma
- Navegación mediante fragmentos de URL

---

### Archivos de Registro y Diferencias

#### **todo_log.txt** (663 bytes)
Registro de referencias cruzadas pendientes de corrección:

```
1999: see HEBREW for 016
2131: see HEBREW for 050
3654: see HEBREW for 018
4013: see HEBREW for 015
...
```

**Propósito:**
- Lista entradas donde el script detectó posibles errores
- Referencias que necesitan revisión manual
- Seguimiento de correcciones pendientes

---

#### **todo-diffs.txt** (14,028 bytes - ~14 KB)
Archivo diff que muestra diferencias entre la edición original y la corregida.

**Correcciones documentadas:**
- Cambios en encabezados y copyright
- Correcciones de typos (ej: "GREEK" → "HEBREW" en referencias)
- Normalización de espaciado y puntuación
- Corrección de números de Strong incorrectos
- Formato consistente de pronunciaciones (ej: `{doo'-o}` en lugar de `doo'-o`)
- Corrección de derivaciones (ej: `from 3203` → `from 3303`)
- Eliminación de líneas en blanco innecesarias

**Ejemplos de correcciones:**
```diff
- see GREEK for 5689
+ see HEBREW for 5689

- from 575 and the middle voice of otheo or otho (to shove); to push
+ from 575 and the middle voice of otheo {o-theh'-o} or otho {o'-tho} (to shove); to push

- a shorter (and probably original) form of 1691; me:--I, me, my.
+ a shorter (and probably original from of 1691; me:--I, me, my.
```

---

#### **.gitignore** (11 bytes)
Archivos ignorados por Git (típicamente archivos generados o temporales)

---

### Directorio **greek/** (8 items)

Contiene los archivos del diccionario griego de Strong.

#### Archivos:

##### **strongsgreek.dat** (989,987 bytes - ~990 KB)
Archivo de texto original del diccionario griego en formato ASCII/transliteración.
- Codificación: UTF-8
- Formato específico para importación en Online Bible
- Base para la conversión a XML/JSON

##### **strongs-greek-dictionary.js** (1,200,839 bytes - ~1.2 MB)
Diccionario griego en formato JavaScript/JSON generado.
- Estructura: Objeto con claves como 'G1', 'G2', etc.
- Cada entrada contiene: lemma, translit, kjv_def, strongs_def, derivation
- Usado directamente en aplicaciones JavaScript

##### **strongs-greek-spellings.dic** (121,870 bytes - ~122 KB)
Diccionario de ortografías griegas.
- Formato de diccionario para corrector ortográfico
- Contiene variaciones ortográficas

##### **StrongsGreekDictionaryXML_1.4.zip** (795,608 bytes - ~796 KB)
Archivo ZIP comprimido con la versión XML 1.4 del diccionario griego.

##### **StrongsGreekDictionaryXML-to-JSON.pl** (3,945 bytes - ~4 KB)
Script en Perl para convertir XML griego a JSON/JavaScript.

**Dependencias:**
```perl
use strict;
use warnings;
use utf8;
use open ':encoding(utf8)';
use Algorithm::Diff;
use Unicode::Normalize qw(decompose NFC);
use Data::Dumper;
use JSON;
use XML::LibXML;
```

**Proceso:**

1. **Encabezado del archivo:**
```perl
print OUT <<HEAD;
/**
 * Dictionary of Greek Words taken from Strong's Exhaustive Concordance
 * by James Strong, S.T.D., LL.D. 1890
 * 
 * JSON version
 * Copyright 2009, Open Scriptures. CC-BY-SA. Derived from XML.
 *
 * XML e-text version by Ulrik Petersen (2006)
 * ...
 */
HEAD
```

2. **Primera pasada - recolección de lemmas:**
```perl
my %strongsGreekDict = ();
my $parser = XML::LibXML->new();
my $strongsGreekDoc = $parser->parse_file("StrongsGreekDictionaryXML_1.4/strongsgreek.xml");
my @entries = $strongsGreekDoc->findnodes('//entry');

foreach my $entry (@entries){
    my $greek = $entry->findnodes('./greek')->item(0) or next;
    $def->{lemma} = $greek->getAttribute('unicode');
    $strongsGreekDict{'G' . int $entry->getAttribute('strongs')} = $def;
}
```

3. **Segunda pasada - procesamiento completo:**
   - Reemplaza referencias `<strongsref>` con números de Strong
   - Para referencias griegas: agrega lemma entre paréntesis
   - Para referencias hebreas: prefija con 'H'
   
```perl
foreach($entry->findnodes('.//strongsref')){
    if($_->getAttribute('language') ne 'GREEK'){
        $_->replaceNode($strongsGreekDoc->createTextNode('H' . $_->getAttribute('strongs')));
    }
    else {
        my $root_strongs = 'G' . (int $_->getAttribute('strongs'));
        my $root_lemma = '';
        if ( $strongsGreekDict{$root_strongs} ) {
            $root_lemma = ' (' . $strongsGreekDict{$root_strongs}->{lemma} . ')';
        }
        $_->replaceNode($strongsGreekDoc->createTextNode( $root_strongs . $root_lemma ));
    }
}
```

4. **Extracción de campos:**
```perl
# Transliteración
if($el = $entry->findnodes('./greek')->item(0)){
    my $value = $el->getAttribute('translit');
    $value =~ s{\s+}{ }g;
    $strongsGreekDict{$strongs}->{translit} = $value;
}

# Definición KJV
if($el = $entry->findnodes('./kjv_def')->item(0)){
    my $value = $el->textContent;
    $value =~ s{\s+}{ }g;
    $value =~ s/\.$//;
    $value =~ s/^:--//;
    $strongsGreekDict{$strongs}->{kjv_def} = $value;
}

# Definición Strong's
if($el = $entry->findnodes('./strongs_def')->item(0)){
    my $value = $el->textContent;
    $value =~ s{\s+}{ }g;
    $strongsGreekDict{$strongs}->{strongs_def} = $value;
}

# Derivación
if($el = $entry->findnodes('./strongs_derivation')->item(0)){
    my $value = $el->textContent;
    $value =~ s{\s+}{ }g;
    $strongsGreekDict{$strongs}->{derivation} = $value;
}
```

5. **Generación de salida:**
```perl
my $json = NFC to_json(\%strongsGreekDict);
$json =~ s/(?<=\},)/\n/g;
print OUT "var strongsGreekDictionary = $json; module.exports = strongsGreekDictionary;";
```

**Salida:** `strongs-greek-dictionary.js`

---

##### **StrongsGreekDictionaryXML_1.4/** (subdirectorio)
Contiene la versión XML 1.4 del diccionario griego.

###### **strongsgreek.xml** (2,636,209 bytes - ~2.6 MB)
Archivo XML principal del diccionario griego.
- Estructura OSIS/XML
- Contiene entradas con:
  - `<greek>`: palabra griega con atributos `unicode` y `translit`
  - `<kjv_def>`: definición KJV
  - `<strongs_def>`: definición de Strong
  - `<strongs_derivation>`: derivación etimológica
  - `<strongsref>`: referencias a otros números de Strong

###### **strongsgreek.dat** (988,559 bytes - ~989 KB)
Copia del archivo .dat original

###### **README.txt** (806 bytes)
Documentación de la versión XML 1.4:
- Créditos a Ulrik Petersen (2006)
- Descripción de la conversión de ASCII a UTF-8
- Información de contacto para reportar errores

---

### Directorio **hebrew/** (5 items)

Contiene los archivos del diccionario hebreo de Strong.

#### Archivos:

##### **strongshebrew.dat** (1,456,344 bytes - ~1.5 MB)
Archivo de texto original del diccionario hebreo.
- Codificación: Latin-1
- Formato específico para importación en Online Bible
- Base para la conversión a XML/JSON

##### **strongs-hebrew-dictionary.js** (2,003,130 bytes - ~2 MB)
Diccionario hebreo en formato JavaScript/JSON generado.
- Estructura: Objeto con claves como 'H1', 'H2', etc.
- Cada entrada contiene: lemma, xlit, pron, derivation, strongs_def, kjv_def
- Usado directamente en aplicaciones JavaScript

##### **strongs-hebrew-spellings.dic** (235,079 bytes - ~235 KB)
Diccionario de ortografías hebreas.
- Formato de diccionario para corrector ortográfico
- Contiene variaciones ortográficas

##### **StrongHebrewG.xml** (6,436,400 bytes - ~6.4 MB)
Archivo XML del diccionario hebreo en formato OSIS.
- Estructura OSIS completa
- Contiene palabras con atributos:
  - `@ID`: identificador (número Strong)
  - `@lemma`: palabra hebrea
  - `@xlit`: transliteración
  - `@POS`: parte del discurso/pronunciación
- Notas de diferentes tipos:
  - `type='exegesis'`: exégesis/derivación
  - `type='explanation'`: explicación/definición Strong
  - `type='translation'`: traducción KJV

##### **StrongJson.xslt** (2,460 bytes - ~2.5 KB)
Hoja de estilos XSLT para convertir XML hebreo a JSON/JavaScript.

**Estructura XSLT:**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
                            xmlns:osis="http://www.bibletechnologies.net/2003/OSIS/namespace"
                            xmlns="http://www.w3.org/1999/xhtml">
    <xsl:output method="text" encoding="UTF-8"/>
```

**Plantillas principales:**

1. **Plantilla raíz:**
```xml
<xsl:template match="/">
    <xsl:text>var strongsHebrewDictionary = {</xsl:text>
    <xsl:apply-templates select="osis:osis/osis:osisText/osis:div/osis:div"/>
    <xsl:text>}</xsl:text>
</xsl:template>
```

2. **Plantilla de div (entrada):**
```xml
<xsl:template match="osis:div">
    <xsl:apply-templates select="osis:w[@ID]"/>
    <xsl:apply-templates select="osis:note[@type='exegesis']"/>
    <xsl:apply-templates select="osis:note[@type='explanation']"/>
    <xsl:apply-templates select="osis:note[@type='translation']"/>
    <xsl:apply-templates select="osis:foreign"/>
    <xsl:apply-templates select="osis:list"/>
    <xsl:text>}</xsl:text>
    <xsl:if test="position()!=last()">
        <xsl:text>,
</xsl:text>
    </xsl:if>
</xsl:template>
```

3. **Plantilla de palabra:**
```xml
<xsl:template match="osis:w[@ID]">
    <xsl:text>&quot;</xsl:text>
    <xsl:value-of select="@ID"/>
    <xsl:text>&quot;:{&quot;lemma&quot;:&quot;</xsl:text>
    <xsl:value-of select="@lemma"/>
    <xsl:text>&quot;,&quot;xlit&quot;:&quot;</xsl:text>
    <xsl:value-of select="@xlit"/>
    <xsl:text>&quot;,&quot;pron&quot;:&quot;</xsl:text>
    <xsl:value-of select="@POS"/>
    <xsl:text>&quot;</xsl:text>
</xsl:template>
```

4. **Plantilla de exégesis (derivación):**
```xml
<xsl:template match="osis:note[@type='exegesis']">
    <xsl:text>,&quot;derivation&quot;:&quot;</xsl:text>
    <xsl:apply-templates/>
    <xsl:text>&quot;</xsl:text>
</xsl:template>
```

5. **Plantilla de explicación (definición Strong):**
```xml
<xsl:template match="osis:note[@type='explanation']">
    <xsl:text>,&quot;strongs_def&quot;:&quot;</xsl:text>
    <xsl:apply-templates/>
    <xsl:text>&quot;</xsl:text>
</xsl:template>
```

6. **Plantilla de traducción (definición KJV):**
```xml
<xsl:template match="osis:note[@type='translation']">
    <xsl:text>,&quot;kjv_def&quot;:&quot;</xsl:text>
    <xsl:apply-templates/>
    <xsl:text>&quot;</xsl:text>  
</xsl:template>
```

7. **Plantillas vacías (ignoran contenido):**
```xml
<xsl:template match="osis:foreign"/>
<xsl:template match="osis:list"/>
<xsl:template match="osis:item"/>
```

**Uso:**
```bash
xsltproc StrongJson.xslt StrongHebrewG.xml > strongs-hebrew-dictionary.js
```

---

## Estructura de Datos

### Formato de Entrada Griega (JSON)
```javascript
{
  "G1": {
    "lemma": "ἀγήρ",
    "translit": "agēr",
    "kjv_def": "a field",
    "strongs_def": "probably from ager (a field);",
    "derivation": "probably from ager (a field);"
  }
}
```

### Formato de Entrada Hebrea (JSON)
```javascript
{
  "H1": {
    "lemma": "אָב",
    "xlit": "'ab",
    "pron": "awb",
    "derivation": "a primitive word",
    "strongs_def": "father",
    "kjv_def": "father, chief, principal"
  }
}
```

### Campos Descripción

#### Campos Griegos:
- **lemma**: Palabra griega en Unicode UTF-8
- **translit**: Transliteración al alfabeto latino
- **kjv_def**: Definición según la King James Version
- **strongs_def**: Definición completa de Strong's
- **derivation**: Información etimológica/derivación

#### Campos Hebreos:
- **lemma**: Palabra hebrea en Unicode UTF-8
- **xlit**: Transliteración al alfabeto latino
- **pron**: Pronunciación fonética
- **derivation**: Información etimológica/derivación
- **strongs_def**: Definición completa de Strong's
- **kjv_def**: Definición según la King James Version

---

## Flujo de Trabajo Completo

### Generación del Diccionario Unificado (XHTML)

```bash
perl build.pl
```

**Proceso:**
1. Lee `strongshebrew.dat` (Latin-1) y `strongsgreek.dat` (UTF-8)
2. Parsea cada entrada según formato específico
3. Aplica marcado XML a palabras originales
4. Procesa referencias cruzadas
5. Genera `strongs-dictionary.xhtml`

### Generación del Diccionario Griego (JSON/JS)

```bash
cd greek
perl StrongsGreekDictionaryXML-to-JSON.pl
```

**Proceso:**
1. Lee `StrongsGreekDictionaryXML_1.4/strongsgreek.xml`
2. Primera pasada: recolecta lemmas
3. Segunda pasada: procesa referencias y extrae campos
4. Genera `strongs-greek-dictionary.js`

### Generación del Diccionario Hebreo (JSON/JS)

```bash
cd hebrew
xsltproc StrongJson.xslt StrongHebrewG.xml > strongs-hebrew-dictionary.js
```

**Proceso:**
1. Aplica transformación XSLT a `StrongHebrewG.xml`
2. Extrae campos según plantillas XSLT
3. Genera `strongs-hebrew-dictionary.js`

### Publicación en NPM

```bash
npm publish
```

El paquete npm combina ambos diccionarios vía `index.js`.

---

## Uso del Paquete NPM

### Instalación
```bash
npm install strongs
```

### Uso Básico
```javascript
const strongs = require('strongs');

// Acceso a entrada hebrea
console.log(strongs['H1']);
// {
//   lemma: 'אָב',
//   xlit: "'ab",
//   pron: 'awb',
//   derivation: 'a primitive word',
//   strongs_def: 'father',
//   kjv_def: 'father, chief, principal'
// }

// Acceso a entrada griega
console.log(strongs['G1']);
// {
//   lemma: 'ἀγήρ',
//   translit: 'agēr',
//   kjv_def: 'a field',
//   strongs_def: 'probably from ager (a field);',
//   derivation: 'probably from ager (a field);'
// }
```

### Uso de Diccionarios Individuales
```javascript
const hebrew = require('./hebrew/strongs-hebrew-dictionary.js');
const greek = require('./greek/strongs-greek-dictionary.js');

// Solo hebreo
console.log(hebrew['H1']);

// Solo griego
console.log(greek['G1']);
```

---

## Historia y Créditos

### James Strong (1890)
- Autor original de Strong's Exhaustive Concordance
- Publicado en 1890
- Dominio Público

### Michael Grier (1996)
- Produjo el e-text original
- mgrier@pdnt.com
- Descargado de http://members.tripod.com/~SoftIdeas
- Formato para Online Bible for DOS

### Ulrik Petersen (2006)
- Preparó la versión XML del diccionario griego
- http://ulrikp.org
- Convirtió transliteración ASCII a UTF-8 griego real
- Incluye DTD standalone

### Weston Ruter (2008)
- Creó la edición corregida
- http://weston.ruter.net/
- Detectó y corrigió numerosos typos
- Creó el script build.pl
- Publicó bajo MIT License
- Base: módulos SWORD versión 1.2 (2002-01-01)

### Ben Dwyer
- Autor del paquete npm actual
- ben@scruffian.com
- Mantenedor del repositorio GitHub

### Open Scriptures
- Organización que hospeda el proyecto
- http://openscriptures.org/
- Licencia GPL 3.0 para el trabajo derivado

---

## Licencias

### Strong's Original (1890)
- **Dominio Público**
- James Strong, S.T.D., LL.D.

### E-text de Michael Grier (1996)
- **Dominio Público**

### XML de Ulrik Petersen (2006)
- **Dominio Público** (con solicitud de reportar errores)

### Edición Corregida de Weston Ruter (2008)
- **MIT License**
- Copyright (c) 2008, Weston Ruter
- Permite uso, copia, modificación, publicación, distribución, sublicencia y venta
- Requiere incluir aviso de copyright y permiso

### Proyecto Open Scriptures
- **GPL 3.0 License**
- Copyright © 2008, Open Scriptures

### Paquete NPM
- **Licencia heredada** de los archivos fuente
- Combinación de dominio público y licencias permisivas

---

## Casos de Uso

### Para Desarrolladores Web
```javascript
// Búsqueda de definiciones
function getStrongDef(number) {
    return strongs[number];
}

// Búsqueda por palabra
function searchByLemma(lemma) {
    const results = [];
    for (const key in strongs) {
        if (strongs[key].lemma === lemma) {
            results.push({ key, data: strongs[key] });
        }
    }
    return results;
}
```

### Para Aplicaciones de Estudio Bíblico
- Integración con textos bíblicos
- Tooltips con definiciones al pasar el mouse
- Búsqueda de palabras originales
- Análisis de concordancias

### Para Correctores Ortográficos
- Uso de archivos .dic paraspell checking
- Soporte para palabras griegas y hebreas

### Para Análisis Lingüístico
- Extracción de derivaciones etimológicas
- Comparación de definiciones KJV vs Strong
- Estudio de relaciones entre palabras

---

## Integración con Otros Proyectos

### Con HebrewLexicon
- Los números de Strong pueden usarse como claves
- Referencias cruzadas con Brown-Driver-Briggs
- Enlace a TWOT numbers

### Con GreekResources
- Complementa la Greek Word List
- Proporciona definiciones completas
- Referencias a Abbott-Smith

### Con morphhb
- Los lemmas de morphhb corresponden a números de Strong
- Puede usarse para enriquecer datos morfológicos
- Integración con OSHB

---

## Limitaciones y Consideraciones

### Codificación
- Archivos .dat originales en diferentes codificaciones (Latin-1 vs UTF-8)
- Requiere manejo cuidadoso de encoding

### Formato Original
- Formato específico para Online Bible
- No es un formato estándar
- Requiere parseo personalizado

### Referencias Cruzadas
- Algunas referencias pueden estar rotas
- Requiere validación manual (ver todo_log.txt)
- Referencias entre hebreo y griego pueden ser ambiguas

### Calidad de Datos
- E-text original puede tener typos
- Se requiere corrección continua
- Algunas entradas pueden estar incompletas

---

## Mantenimiento

### Proceso de Actualización
1. Identificar errores o mejoras
2. Actualizar archivos .dat o XML
3. Regenerar archivos JSON/JS
4. Actualizar versión en package.json
5. Publicar nueva versión en npm
6. Documentar cambios

### Correcciones Pendientes
- Revisar entradas en todo_log.txt
- Validar referencias cruzadas
- Corregir typos reportados
- Mejorar consistencia de formato

---

## Recursos Externos

### Enlaces
- Repositorio: https://github.com/openscriptures/strongs
- NPM: https://www.npmjs.com/package/strongs
- Open Scriptures: http://openscriptures.org/
- Ulrik Petersen: http://ulrikp.org
- Weston Ruter: http://weston.ruter.net/
- SWORD Project: http://www.crosswire.org/sword/

### Fuentes de Datos
- Original: Strong's Exhaustive Concordance (1890)
- E-text: Michael Grier (1996)
- XML Griego: Ulrik Petersen (2006)
- Edición Corregida: Weston Ruter (2008)

---

## Conclusión

**Strong's Dictionaries** es un proyecto fundamental que democratiza el acceso a los diccionarios de Strong's Exhaustive Concordance en formatos modernos y programáticamente accesibles. A través de scripts de conversión en Perl y XSLT, transforma datos históricos en recursos JSON/JavaScript listos para uso web. La combinación de diccionarios hebreo y griego en un solo paquete npm facilita enormemente el desarrollo de herramientas de estudio bíblico. El proyecto mantiene un equilibrio entre respetar las fuentes originales (dominio público) y proporcionar mejoras modernas (licencias permisivas), asegurando que este recurso valioso siga siendo accesible y útil para generaciones futuras de estudiantes y desarrolladores.
