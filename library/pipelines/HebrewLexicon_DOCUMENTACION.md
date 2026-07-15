# Documentación Detallada - HebrewLexicon

## Descripción General

**HebrewLexicon** es el léxico hebreo del Open Scriptures Hebrew Bible (OSHB), un proyecto modular que proporciona un sistema completo de lexografía hebrea bíblica. El léxico está diseñado para ser un puente entre la accesibilidad y ubicuidad del Diccionario de Strong, y la exhaustividad y precisión del Brown-Driver-Briggs (BDB).

**Fecha de última actualización:** 27 de agosto de 2019  
**Licencia:** Creative Commons Attribution 4.0 International  
**Atribución:** Open Scriptures Hebrew Bible Project  
**Texto original:** Dominio Público (Brown, Driver, Briggs y Strong's)

---

## Estructura Modular del Léxico

El léxico se compone de tres archivos principales XML que forman la base del sistema:

### 1. **BrownDriverBriggs.xml** (2,911,253 bytes - ~2.9 MB)

#### Descripción
- Contiene el contenido actual del diccionario Brown-Driver-Briggs (BDB)
- Es una obra en progreso constante
- Las entradas pueden completarse con el tiempo
- Áreas de mejora potencial:
  - Completación de referencias bíblicas
  - Adición de palabras hebreas faltantes
  - Enriquecimiento de definiciones

#### Estructura (según BdbSchema.xsd)
```xml
<lexicon>
  <part id="ID" title="Título" xml:lang="es">
    <section id="ID">
      <entry id="ID" type="entry|root" cite="full|partial" form="true|false" mod="IVXLCDM">
        <w mod="IVXLCDM" src="IDREF">palabra</w>
        <pos>parte del discurso</pos>
        <stem>raíz</stem>
        <asp>aspecto</asp>
        <def>definición</def>
        <em>énfasis</em>
        <sense n="número">
          <!-- sub-definiciones anidadas -->
        </sense>
        <ref r="referencia">texto</ref>
        <foreign xml:lang="idioma">texto extranjero</foreign>
        <status p="página">estado</status>
        <page p="número_página"/>
      </entry>
      <page p="número_página"/>
    </section>
  </part>
</lexicon>
```

#### Elementos Principales
- **lexicon**: Elemento raíz del léxico
- **part**: División principal del léxico (por parte del discurso o categoría)
- **section**: Secciones dentro de cada parte
- **entry**: Entrada léxica individual
  - **type**: "root" (raíz) o "entry" (entrada normal)
  - **cite**: "full" (cita completa) o "partial" (cita parcial)
  - **form**: indica si tiene forma léxica
  - **mod**: modificadores en números romanos
- **w**: Palabra hebrea con atributos opcionales
- **pos**: Parte del discurso
- **stem**: Raíz de la palabra
- **asp**: Aspecto gramatical
- **def**: Definición
- **em**: Énfasis o nota importante
- **sense**: Sub-definición o sentido específico
- **ref**: Referencia bíblica
- **foreign**: Texto en idioma extranjero
- **status**: Estado de la entrada con número de página
- **page**: Marcador de número de página

---

### 2. **HebrewStrong.xml** (2,749,042 bytes - ~2.7 MB)

#### Descripción
- Contenido del Diccionario Hebreo de Strong
- Ha sufrido numerosas correcciones desde la oferta inicial
- Presenta un formato significativamente diferente al original
- Entradas duplicadas han sido re combinadas
- Layout optimizado para mejor estructura y accesibilidad

#### Estructura (según StrongSchema.xsd)
```xml
<lexicon>
  <part xml:lang="es">
    <entry id="ID">
      <w>palabra</w>
      <pos>parte del discurso</pos>
      <def>definición</def>
      <!-- otros elementos según necesidad -->
    </entry>
  </part>
</lexicon>
```

#### Mejoras Implementadas
- Recombinación de entradas duplicadas
- Corrección de errores de transcripción
- Estructuración más consistente
- Mejor organización por partes del discurso

---

### 3. **LexicalIndex.xml** (1,782,592 bytes - ~1.8 MB)

#### Descripción
- El punto de encuentro entre BDB, Strong y números TWOT
- Significativamente mejorado desde el Diccionario de Strong original
- Incorpora correcciones surgidas durante la construcción del nuevo léxico
- Funciona como índice maestro que unifica los tres sistemas

#### Propósito
El índice léxico está diseñado para:
- **Puente entre sistemas**: Conectar la accesibilidad de Strong con la profundidad de BDB
- **Para expertos en hebreo**: Acceso directo a BDB en sus propios términos
- **Para usuarios de Strong**: Acceso vía números de Strong familiar
- **Integración TWOT**: Referencias al Theological Wordbook of the Old Testament

#### Estructura (según LiSchema.xsd)
```xml
<index>
  <part xml:lang="es">
    <entry id="ID">
      <w xlit="transliteración">palabra</w>
      <pos>parte del discurso</pos>
      <def>definición</def>
      <xref bdb="ID_BDB" strong="ID_Strong" aug="ID_Aug" twot="TWOT"/>
      <etym root="raíz" type="main|sub|single">etimología</etym>
    </entry>
  </part>
</index>
```

#### Elementos Principales
- **index**: Elemento raíz del índice
- **part**: División por idioma o categoría
- **entry**: Entrada del índice
- **w**: Palabra hebrea con transliteración opcional
  - **xlit**: Transliteración alfabética
- **pos**: Parte del discurso
- **def**: Definición resumida
- **xref**: Referencias cruzadas
  - **bdb**: ID correspondiente en BrownDriverBriggs.xml
  - **strong**: ID correspondiente en HebrewStrong.xml
  - **aug**: ID del número augmentado de OSHB
  - **twot**: Número TWOT (Theological Wordbook)
- **etym**: Información etimológica
  - **root**: Raíz de la palabra
  - **type**: "main" (principal), "sub" (subordinada), o "single" (única)

---

## Archivos Adicionales

### Archivos de Esquema XML

#### **BdbSchema.xsd** (4,381 bytes)
- Esquema XML para BrownDriverBriggs.xml
- Define la estructura válida del archivo BDB
- Versión 1.0, liberado al dominio público
- Incluye documentación en el elemento annotation

#### **LiSchema.xsd** (2,283 bytes)
- Esquema XML para LexicalIndex.xml
- Define la estructura válida del índice léxico
- Versión 1.0, liberado al dominio público
- Especifica tipos de datos y restricciones

#### **StrongSchema.xsd** (1,796 bytes)
- Esquema XML para HebrewStrong.xml
- Define la estructura válida del diccionario de Strong
- Versión 1.0, liberado al dominio público

---

### Archivos de Datos Auxiliares

#### **AugIndex.xml** (213,975 bytes - ~214 KB)
- Mapa de los números augmentados de Strong del OSHB a los IDs del índice léxico
- Esencial para mantener la correspondencia entre sistemas
- Permite traducir entre el sistema OSHB y el índice léxico

#### **BDBPartsOfSpeech.xml** (8,830 bytes - ~8.8 KB)
- Definición de las partes del discurso usadas en BDB
- Estandariza la terminología gramatical
- Facilita la clasificación consistente

#### **PartsOfSpeech.xml** (3,662 bytes - ~3.7 KB)
- Definición general de partes del discurso
- Usado en múltiples componentes del léxico
- Proporciona consistencia terminológica

---

### Archivos de Documentación

#### **HebrewLexicon.pdf** (125,287 bytes - ~125 KB)
- Documentación completa para todas las partes del léxico
- Guía de uso y referencia
- Explicación de la estructura y propósito

#### **readme.md** (2,503 bytes - ~2.5 KB)
- Documentación general del proyecto
- Descripción de los componentes principales
- Información sobre licencias y atribución

#### **index.html** (3,587 bytes - ~3.6 KB)
- Página de inicio del proyecto léxico
- Interfaz web para acceder a los recursos
- Punto de entrada para la aplicación

---

### Directorios

#### **HomeFiles/** (16 items)
- Expandido significativamente para implementar la Lexicon App
- Contiene archivos para la aplicación web del léxico
- Demuestra las posibilidades del léxico
- Incluye:
  - **Image/**: Gráficos e imágenes (3 items)
  - **Script/**: Scripts JavaScript (7 items)
  - **Style/**: Hojas de estilo CSS (1 item)
  - **Transform/**: Transformaciones XSLT (3 items)
  - **Lexicon.html**: Aplicación principal del léxico
  - **readme.md**: Documentación de HomeFiles

#### **OldLexicon/** (7 items)
- Versión anterior del léxico
- Mantenido para referencia histórica
- Puede contener formatos obsoletos

#### **sinri/** (4 items)
- Directorio con recursos específicos (propósito no especificado en readme)
- Puede contener herramientas o datos auxiliares

---

## Sistema de Referencias Cruzadas

### Flujo de Referencias

```
┌─────────────────┐
│  HebrewStrong   │
│    (Strong)     │
└────────┬────────┘
         │ xref:strong
         ↓
┌─────────────────┐
│  LexicalIndex   │
│   (Índice MA)   │
└────────┬────────┘
         │ xref:bdb
         ↓
┌─────────────────┐
│ BrownDriverBri- │
│     ggs (BDB)   │
└─────────────────┘
```

### Mapeo de Sistemas

#### Desde Strong hasta BDB
1. Usuario busca por número de Strong en HebrewStrong.xml
2. LexicalIndex.xml proporciona el xref:bdb correspondiente
3. Usuario accede a la entrada completa en BrownDriverBriggs.xml

#### Desde OSHB hasta el Léxico
1. OSHB usa números augmentados de Strong
2. AugIndex.xml mapea números augmentados a IDs del LexicalIndex
3. LexicalIndex.xml proporciona acceso a BDB y Strong

#### Desde TWOT
1. Usuario tiene número TWOT
2. LexicalIndex.xml incluye xref:twot
3. Permite cruzar referencias con el Theological Wordbook

---

## Estructura de Datos Detallada

### Tipos de Entradas en BDB

#### entryCT (Tipo de entrada compleja)
- **Atributos:**
  - `id`: Identificador único (requerido)
  - `type`: "root" o "entry" (default: "entry")
  - `cite`: "full" o "partial" (default: "partial")
  - `form`: booleano (default: "true")
  - `mod`: Lista de modificadores (números romanos)

- **Elementos hijos:**
  - `w`: Palabra hebrea
  - `pos`: Parte del discurso
  - `stem`: Raíz
  - `asp`: Aspecto
  - `def`: Definición
  - `em`: Énfasis
  - `sense`: Sentido anidado
  - `ref`: Referencia
  - `foreign`: Texto extranjero
  - `status`: Estado
  - `page`: Número de página

#### senseCT (Tipo de sentido anidado)
- Permite definiciones jerárquicas
- Atributo `n` para número de sentido
- Puede contener sub-sentidos recursivamente

#### refCT (Tipo de referencia)
- Contenido: texto de la referencia
- Atributo `r`: referencia formateada

#### foreignCT (Tipo de texto extranjero)
- Contenido: texto en idioma extranjero
- Atributo `xml:lang`: código de idioma

---

### Tipos de Entradas en LexicalIndex

#### entryCT (Tipo de entrada del índice)
- **Atributos:**
  - `id`: Identificador único (requerido)

- **Elementos hijos:**
  - `w`: Palabra hebrea con transliteración
  - `pos`: Parte del discurso
  - `def`: Definición
  - `xref`: Referencias cruzadas
  - `etym`: Etimología

#### xrefCT (Tipo de referencia cruzada)
- **Atributos:**
  - `bdb`: ID en BrownDriverBriggs.xml
  - `strong`: ID en HebrewStrong.xml
  - `aug`: ID augmentado de OSHB
  - `twot`: Número TWOT

#### etymCT (Tipo de etimología)
- Contenido: información etimológica
- **Atributos:**
  - `root`: raíz de la palabra
  - `type`: "main", "sub", o "single" (requerido)

---

## Aplicación Web (Lexicon App)

### Implementación
- Ubicada en el directorio HomeFiles
- Expandida significativamente en actualizaciones recientes
- Demuestra las posibilidades del léxico

### Funcionalidades
- Búsqueda de palabras hebreas
- Acceso por números de Strong
- Navegación por partes del discurso
- Referencias cruzadas entre sistemas
- Visualización de etimologías
- Acceso a definiciones de BDB

### Componentes
- **Transform/**: Transformaciones XSLT para convertir XML a HTML
- **Script/**: Lógica JavaScript para interactividad
- **Style/**: Estilos CSS para presentación
- **Image/**: Gráficos y elementos visuales

---

## Consideraciones sobre TWOT

### Uso de Números TWOT
- Incluidos solo para fines de referencia
- NO hay transcripción directa del Theological Wordbook of the Old Testament
- Los números permiten cruzar referencias con recursos externos
- El contenido de TWOT no está incluido en el léxico

### Limitaciones
- Solo se proporcionan números, no definiciones
- Los usuarios deben acceder a TWOT por separado
- No hay integración de contenido de TWOT

---

## Licencia y Derechos

### Datos del Léxico
- **Licencia:** Creative Commons Attribution 4.0 International
- **Atribución requerida:** Open Scriptures Hebrew Bible Project

### Textos Originales
- **Brown, Driver, Briggs:** Dominio Público
- **Strong's Hebrew Dictionary:** Dominio Público
- Estos textos permanecen en el dominio público independientemente de la licencia del léxico

### Esquemas XML
- Liberados al dominio público
- Pueden usarse libremente sin restricciones

---

## Historial de Actualizaciones

### 27 de agosto de 2019
- Actualización general del proyecto

### 2 de agosto de 2019
- Expansión significativa de HomeFiles
- Implementación de la Lexicon App

### 5 de julio de 2013
- Versión inicial documentada
- Establecimiento de la estructura modular

---

## Reconocimientos

### Contribuidores
- **Daniel Owens**: Ayuda significativa, especialmente en:
  - Transcripción de entradas principales
  - Entradas no listadas en Strong's
  - Corrección y verificación de datos

### Agradecimientos
- A todos los contribuidores que han ayudado a transcribir y verificar datos
- A la comunidad de Open Scriptures por el apoyo continuo

---

## Casos de Uso

### Para Estudiantes de Hebreo
- Búsqueda rápida de palabras hebreas
- Acceso a definiciones de BDB
- Consulta de números de Strong familiares
- Estudio de etimologías

### Para Desarrolladores
- Integración del léxico en aplicaciones web
- Uso de esquemas XML para validación
- Implementación de búsquedas complejas
- Creación de herramientas de estudio bíblico

### Para Investigadores
- Acceso a datos lexicográficos estructurados
- Referencias cruzadas entre sistemas
- Análisis de uso de palabras
- Estudio de etimologías

### Para Traductores
- Consulta de significados precisos
- Acceso a múltiples diccionarios
- Verificación de contextos de uso
- Referencias a TWOT para profundidad teológica

---

## Flujo de Trabajo Típico

### Búsqueda por Número de Strong
1. Usuario tiene número de Strong (ej: H1234)
2. Busca en HebrewStrong.xml
3. Usa LexicalIndex.xml para encontrar xref:bdb
4. Accede a BrownDriverBriggs.xml para definición completa
5. Puede consultar xref:twot si está disponible

### Búsqueda por Palabra Hebrea
1. Usuario tiene palabra hebrea
2. Busca en LexicalIndex.xml
3. Obtiene:
   - Definición resumida
   - Parte del discurso
   - Referencias a BDB y Strong
   - Información etimológica
4. Puede profundizar en BDB si es necesario

### Desde OSHB
1. OSHB proporciona número augmentado de Strong
2. AugIndex.xml mapea a ID de LexicalIndex
3. LexicalIndex proporciona acceso completo
4. Usuario puede navegar a BDB o Strong según prefiera

---

## Limitaciones y Consideraciones

### Estado de BDB
- Es una obra en progreso
- Algunas entradas pueden estar incompletas
- Las referencias bíblicas pueden necesitar completarse
- Requiere mantenimiento continuo

### TWOT
- Solo números, no contenido
- Requiere acceso externo a TWOT
- No hay integración de definiciones

### Complejidad
- Sistema modular requiere comprensión de múltiples archivos
- Referencias cruzadas pueden ser complejas
- Requiere familiaridad con esquemas XML

---

## Conclusión

**HebrewLexicon** es un sistema léxico hebreo bíblico integral y modular que combina lo mejor de múltiples tradiciones lexicográficas. Su diseño como puente entre la accesibilidad de Strong y la profundidad de BDB lo hace valioso tanto para principiantes como para expertos. La estructura XML bien definida, los esquemas proporcionados y la aplicación web demostrativa lo convierten en un recurso flexible y potente para el estudio del hebreo bíblico.
