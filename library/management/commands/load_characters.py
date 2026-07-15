"""
Django management command to load all biblical characters/names
into the Character model.

Usage:
    python manage.py load_characters

Or run directly with:
    python load_characters.py  (after configuring Django settings below)

Place this file at:
    <your_app>/management/commands/load_characters.py
"""

import os
import django


from django.core.management.base import BaseCommand

CHARACTERS = [
    {
        "spanish": "Jesucristo",
        "hebrew": "בן יהוה משיח",
        "aramaic": "ܒܪ ܝܗܘܗ ܡܫܝܚܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤔𐤉𐤇",
        "greek": "Ἰησοῦς Χριστός",
        "description": "Hijo de Dios, el Mesías prometido y Salvador del mundo según el Nuevo Testamento",
        "meaning": "Ungido, Salvador, Hijo de Dios"
    },
    {
        "spanish": "Cristo",
        "hebrew": "משיח",
        "aramaic": "ܡܫܝܚܐ",
        "phoenician": "𐤌𐤔𐤉𐤇",
        "greek": "Χριστός",
        "description": "Título que significa el Ungido, usado para referirse al Mesías",
        "meaning": "El Ungido, Mesías"
    },
    {
        "spanish": "Mesías",
        "hebrew": "משיח",
        "aramaic": "ܡܫܝܚܐ",
        "phoenician": "𐤌𐤔𐤉𐤇",
        "greek": "Μεσσίας",
        "description": "El libertador prometido de Israel, ungido por Dios para salvar a su pueblo",
        "meaning": "El Ungido, Libertador"
    },
    {
        "spanish": "Señor Jesucristo",
        "hebrew": "אדני בן יהוה",
        "aramaic": "ܡܪܝܐ ܒܪ ܝܗܘܗ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄",
        "greek": "Κύριος Ἰησοῦς Χριστός",
        "description": "Título de autoridad y divinidad aplicado al Salvador",
        "meaning": "Señor y Salvador Ungido"
    },
    {
        "spanish": "Jesús el Cristo",
        "hebrew": "בן יהוה משיח",
        "aramaic": "ܒܪ ܝܗܘܗ ܡܫܝܚܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤔𐤉𐤇",
        "greek": "Ἰησοῦς ὁ Χριστός",
        "description": "Identificado como el Cristo o Mesías prometido en las Escrituras",
        "meaning": "Dios salva, el Ungido"
    },
    {
        "spanish": "Jesús el Mesías",
        "hebrew": "בן יהוה משיח",
        "aramaic": "ܒܪ ܝܗܘܗ ܡܫܝܚܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤔𐤉𐤇",
        "greek": "Ἰησοῦς ὁ Μεσσίας",
        "description": "Como el Mesías libertador prometido en las Escrituras",
        "meaning": "Dios salva, el Ungido"
    },
    {
        "spanish": "Hijo del Altísimo",
        "hebrew": "בן עליון",
        "aramaic": "ܒܪ ܥܠܝܐ",
        "phoenician": "𐤁𐤍 𐤏𐤋𐤉𐤅𐤍",
        "greek": "Υἱὸς τοῦ Ὑψίστου",
        "description": "Título divino que indica la relación con Dios Padre",
        "meaning": "Hijo de Dios Supremo"
    },
    {
        "spanish": "Hijo del Hombre",
        "hebrew": "בן אדם",
        "aramaic": "ܒܪ ܐܢܫܐ",
        "phoenician": "𐤁𐤍 𐤀𐤃𐤌",
        "greek": "Υἱὸς τοῦ ἀνθρώπου",
        "description": "Título mesiánico usado por Jesús para referirse a sí mismo",
        "meaning": "El Hijo del ser humano"
    },
    {
        "spanish": "Cordero de Dios",
        "hebrew": "שה אלהים",
        "aramaic": "ܐܡܪܐ ܕܐܠܗܐ",
        "phoenician": "𐤔𐤄 𐤀𐤋𐤄𐤉𐤌",
        "greek": "Ἀμνὸς τοῦ Θεοῦ",
        "description": "Símbolo del sacrificio perfecto por los pecados del mundo",
        "meaning": "Sacrificio perfecto, Salvador"
    },
    {
        "spanish": "Rey de Reyes",
        "hebrew": "מלך מלכים",
        "aramaic": "ܡܠܟܐ ܕܡܠܟܝܐ",
        "phoenician": "𐤌𐤋𐤊 𐤌𐤋𐤊𐤉𐤌",
        "greek": "Βασιλεὺς βασιλέων",
        "description": "Título supremo que indica la autoridad absoluta sobre todos",
        "meaning": "Soberano supremo"
    },
    {
        "spanish": "Señor de Señores",
        "hebrew": "אדון האדונים",
        "aramaic": "ܡܪܝܐ ܕܡܪܝܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤃𐤍𐤉𐤌",
        "greek": "Κύριος κυρίων",
        "description": "Título que expresa la autoridad suprema sobre todo gobernante",
        "meaning": "Autoridad suprema"
    },
    {
        "spanish": "Príncipe de Paz",
        "hebrew": "שר שלום",
        "aramaic": "ܫܪ ܫܠܡܐ",
        "phoenician": "𐤔𐤓 𐤔𐤋𐤅𐤌",
        "greek": "Ἄρχων εἰρήνης",
        "description": "Título mesiánico que anuncia la paz que traerá",
        "meaning": "Gobernante de paz"
    },
    {
        "spanish": "Padre Eterno",
        "description": "Creador de todas las cosas, existe desde la eternidad",
        "meaning": "Padre sin fin, Dios eterno",
        "hebrew": "אב עולם",
        "aramaic": "ܐܒܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤁 𐤏𐤃",
        "greek": "Πατὴρ Αἰώνιος"
    },
    {
        "spanish": "Dios Fuerte",
        "description": "Todopoderoso, fortaleza y refugio de su pueblo",
        "meaning": "Dios poderoso, fortaleza",
        "hebrew": "אל גיבור",
        "aramaic": "ܐܠ ܚܝܠܐ",
        "phoenician": "𐤀𐤋 𐤂𐤁𐤅𐤓",
        "greek": "Θεὸς ἰσχυρός"
    },
    {
        "spanish": "Dios eterno",
        "description": "Sin principio ni fin, existe por siempre",
        "meaning": "Dios sin principio ni fin",
        "hebrew": "אל עולם",
        "aramaic": "ܐܠ ܥܠܡܐ",
        "phoenician": "𐤀𐤋 𐤏𐤅𐤋𐤌",
        "greek": "Θεὸς Αἰώνιος"
    },
    {
        "spanish": "Dios vivo",
        "description": "Tiene vida en sí mismo y da vida a todos",
        "meaning": "Dios que tiene vida",
        "hebrew": "אל חי",
        "aramaic": "ܐܠ ܚܝܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤇𐤉",
        "greek": "Θεὸς ζῶν"
    },
    {
        "spanish": "Dios de los cielos",
        "description": "Soberano sobre todo lo creado en los cielos",
        "meaning": "Dios celestial, soberano",
        "hebrew": "אל השמים",
        "aramaic": "ܐܠ ܕܫܡܝܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤔𐤌𐤉𐤌",
        "greek": "Θεὸς τοῦ οὐρανοῦ"
    },
    {
        "spanish": "Dios de toda la tierra",
        "description": "Soberano sobre toda la tierra y todo lo que en ella hay",
        "meaning": "Dios universal, creador",
        "hebrew": "אל כל הארץ",
        "aramaic": "ܐܠ ܟܠ ܐܪܥܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤊𐤋 𐤀𐤓𐤑",
        "greek": "Θεὸς πάσης τῆς γῆς"
    },
    {
        "spanish": "Dios de gloria",
        "description": "Manifiesta su gloria y majestad",
        "meaning": "Dios glorioso, majestuoso",
        "hebrew": "אל הכבוד",
        "aramaic": "ܐܠ ܕܫܘܒܚܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤊𐤁𐤅𐤃",
        "greek": "Θεὸς τῆς δόξης"
    },
    {
        "spanish": "Dios de verdad",
        "description": "Es la verdad misma y no puede mentir",
        "meaning": "Dios veraz, fiel",
        "hebrew": "אל האמת",
        "aramaic": "ܐܠ ܕܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤀𐤌𐤕",
        "greek": "Θεὸς τῆς ἀληθείας"
    },
    {
        "spanish": "Jehová Jireh",
        "description": "Proveerá todo lo necesario",
        "meaning": "Eterno proveerá",
        "hebrew": "יהוה יראה",
        "aramaic": "ܝܗܘܗ ܢܨܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤓𐤀𐤄",
        "greek": "Κύριος ὁρᾶ"
    },
    {
        "spanish": "Jehová Nissi",
        "description": "Victoria sobre los enemigos",
        "meaning": "Eterno es mi victoria",
        "hebrew": "יהוה נסי",
        "aramaic": "ܝܗܘܗ ܢܨܝ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤍𐤎𐤉",
        "greek": "Κύριος ἡ νίκη"
    },
    {
        "spanish": "Jehová Shalom",
        "description": "Fuente de paz perfecta",
        "meaning": "Eterno es paz",
        "hebrew": "יהוה שלום",
        "aramaic": "ܝܗܘܗ ܫܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤔𐤋𐤅𐤌",
        "greek": "Κύριος εἰρήνη"
    },
    {
        "spanish": "Jehová Sabaot",
        "description": "Comandante de los ejércitos celestiales",
        "meaning": "Eterno de los ejércitos",
        "hebrew": "יהוה צבאות",
        "aramaic": "ܝܗܘܗ ܨܒܘܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕",
        "greek": "Κύριος Σαβαώθ"
    },
    {
        "spanish": "Jehová Rafa",
        "description": "Sanador de todas las enfermedades",
        "meaning": "Eterno sana",
        "hebrew": "יהוה רפא",
        "aramaic": "ܝܗܘܗ ܪܦܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤐𐤀",
        "greek": "Κύριος ὁ θεραπεύων"
    },
    {
        "spanish": "Jehová Tsidkenu",
        "description": "Justicia perfecta",
        "meaning": "Eterno es nuestra justicia",
        "hebrew": "יהוה צדקנו",
        "aramaic": "ܝܗܘܗ ܨܕܩܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒𐤍𐤅",
        "greek": "Κύριος δικαιοσύνη ἡμῶν"
    },
    {
        "spanish": "Jehová Pastor",
        "description": "Cuida y guía a sus ovejas",
        "meaning": "Eterno cuida",
        "hebrew": "יהוה רעה",
        "aramaic": "ܝܗܘܗ ܪܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄",
        "greek": "Κύριος Ποιμήν"
    },
    {
        "spanish": "Jehová Redentor",
        "description": "Rescata a su pueblo",
        "meaning": "Eterno rescata",
        "hebrew": "יהוה גואל",
        "aramaic": "ܝܗܘܗ ܓܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋",
        "greek": "Κύριος Λυτρωτής"
    },
    {
        "spanish": "Jehová Salvador",
        "description": "Libertador de su pueblo",
        "meaning": "Eterno salva",
        "hebrew": "יהוה ישועה",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏",
        "greek": "Κύριος Σωτήρ"
    },
    {
        "spanish": "Jehová Libertador",
        "description": "Libera de la esclavitud",
        "meaning": "Eterno libera",
        "hebrew": "יהוה פדה",
        "aramaic": "ܝܗܘܗ ܦܕܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤐𐤋𐤈",
        "greek": "Κύριος Ἐλευθερωτής"
    },
    {
        "spanish": "Santo de Israel",
        "description": "Apartado para el servicio del pueblo elegido",
        "meaning": "Apartado para Dios",
        "hebrew": "קדוש ישראל",
        "aramaic": "ܩܕܝܫܐ ܕܝܫܪܐܠ",
        "phoenician": "𐤒𐤃𐤔 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Ἅγιος τοῦ Ἰσραήλ"
    },
    {
        "spanish": "Roca de Israel",
        "description": "Refugio firme e inamovible",
        "meaning": "Fuerza y protección",
        "hebrew": "צור ישראל",
        "aramaic": "ܛܘܪܐ ܕܝܫܪܐܠ",
        "phoenician": "𐤑𐤅𐤓 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Πέτρα τοῦ Ἰσραήλ"
    },
    {
        "spanish": "Rey de Israel",
        "description": "Soberano del pueblo elegido",
        "meaning": "Gobernante supremo",
        "hebrew": "מלך ישראל",
        "aramaic": "ܡܠܟܐ ܕܝܫܪܐܠ",
        "phoenician": "𐤌𐤋𐤊 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Βασιλεὺς τοῦ Ἰσραήλ"
    },
    {
        "spanish": "Dios de Israel",
        "description": "Dios del pueblo elegido",
        "meaning": "Divino del pueblo",
        "hebrew": "אל ישראל",
        "aramaic": "ܐܠ ܕܝܫܪܐܠ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Θεὸς τοῦ Ἰσραήλ"
    },
    {
        "spanish": "Dios de nuestros padres",
        "description": "Dios de los patriarcas",
        "meaning": "Dios de los antepasados",
        "hebrew": "אל אבותינו",
        "aramaic": "ܐܠ ܕܐܒܗܬܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤀𐤁𐤅𐤕",
        "greek": "Θεὸς τῶν πατέρων ἡμῶν"
    },
    {
        "spanish": "Dios de Abraham Isaac y Jacob",
        "description": "Dios de los patriarcas de Israel",
        "meaning": "Dios de los padres",
        "hebrew": "אל אברהם יצחק ויעקב",
        "aramaic": "ܐܠ ܕܐܒܪܗܡ ܘܝܨܚܩ ܘܝܥܩܘܒ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤀𐤁𐤓𐤄𐤌 𐤉𐤑𐤇𐤒 𐤉𐤏𐤒𐤁",
        "greek": "Θεὸς Ἀβραὰμ Ἰσαὰκ καὶ Ἰακώβ"
    },
    {
        "spanish": "Alfa y Omega",
        "description": "Principio y fin de todas las cosas",
        "meaning": "Primero y último",
        "hebrew": "אלף ותו",
        "aramaic": "ܐܠܦ ܘܬܘ",
        "phoenician": "𐤀 𐤕",
        "greek": "Ἄλφα καὶ Ὦ"
    },
    {
        "spanish": "Principio y Fin",
        "description": "Origen y destino de todo",
        "meaning": "Comienzo y término",
        "hebrew": "ראשית וסוף",
        "aramaic": "ܪܫܝܬܐ ܘܣܘܦܐ",
        "phoenician": "𐤓𐤀𐤔𐤉𐤕 𐤒𐤑",
        "greek": "Ἀρχὴ καὶ τέλος"
    },
    {
        "spanish": "Primero y Último",
        "description": "Eterno y soberano sobre todo",
        "meaning": "Siempre existe",
        "hebrew": "ראשון ואחרון",
        "aramaic": "ܩܕܡܝܐ ܘܐܚܪܝܐ",
        "phoenician": "𐤓𐤀𐤔𐤅𐤍 𐤀𐤇𐤓𐤅𐤍",
        "greek": "Πρῶτος καὶ ἔσχατος"
    },
    {
        "spanish": "Señor Dios de Israel",
        "description": "Soberano del pueblo elegido",
        "meaning": "Autoridad divina",
        "hebrew": "אדני אלהי ישראל",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܕܝܫܪܐܠ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋𐤄𐤉 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος Θεὸς τοῦ Ἰσραήλ"
    },
    {
        "spanish": "Jesús",
        "description": "Hijo de Dios, Salvador del mundo",
        "meaning": "Salvador",
        "hebrew": "ישוע",
        "aramaic": "ܝܫܘܥ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄",
        "greek": "Ἰησοῦς"
    },
    {
        "spanish": "Jehová",
        "description": "Nombre del Dios de Israel, eterno e inmutable",
        "meaning": "Eterno",
        "hebrew": "יהוה",
        "aramaic": "ܝܗܘܗ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤊",
        "greek": "Κύριος"
    },
    {
        "spanish": "Jehová Dios",
        "description": "Eterno Divino.",
        "meaning": "Eterno, Divino",
        "hebrew": "יהוה אלהים",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤊",
        "greek": "Κύριος ὁ Θεός"
    },
    {
        "spanish": "Jehová tu Dios",
        "description": "Ser Supremo Altísimo",
        "meaning": "Eterno, tu, Divino",
        "hebrew": "יהוה אלהיך",
        "aramaic": "ܝܗܘܗ ܐܠܗܟ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤊",
        "greek": "Κύριος ὁ Θεός σου"
    },
    {
        "spanish": "Jehová nuestro Dios",
        "description": "Ser Supremo Altísimo",
        "meaning": "Eterno, nuestro, Divino",
        "hebrew": "יהוה אלהינו",
        "aramaic": "ܝܗܘܗ ܐܠܗܢ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤊",
        "greek": "Κύριος ὁ Θεὸς ἡμῶν"
    },
    {
        "spanish": "Jehová mi Dios",
        "description": "Ser Supremo Altísimo",
        "meaning": "Eterno, mi, Divino",
        "hebrew": "יהוה אלהי",
        "aramaic": "ܝܗܘܗ ܐܠܗܝ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉",
        "greek": "Κύριος ὁ Θεός μου"
    },
    {
        "spanish": "Jehová Dios de Israel",
        "description": "Eterno Divino del pueblo elegido",
        "meaning": "Eterno, Divino, Pueblo",
        "hebrew": "יהוה אלהי ישראל",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܕܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος ὁ Θεὸς τοῦ Ἰσραήλ"
    },
    {
        "spanish": "Jehová Rey",
        "description": "Eterno Soberano.",
        "meaning": "Eterno, Gobernante",
        "hebrew": "יהוה המלך",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊",
        "greek": "Κύριος ὁ Βασιλεύς"
    },
    {
        "spanish": "Jehová de los Ejércitos",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Ejércitos",
        "hebrew": "יהוה צבאות",
        "aramaic": "ܝܗܘܗ ܨܒܘܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕",
        "greek": "Κύριος τῶν στρατευμάτων"
    },
    {
        "spanish": "Dios Altísimo",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, Altísimo",
        "hebrew": "אל עליון",
        "aramaic": "ܐܠ ܥܠܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤊",
        "greek": "Θεὸς Ὑψίστος"
    },
    {
        "spanish": "Jehová Altísimo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Altísimo",
        "hebrew": "יהוה עליון",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍",
        "greek": "Κύριος Ὑψίστος"
    },
    {
        "spanish": "Hijo de Dios",
        "description": "Descendiente Divino.",
        "meaning": "Hijo, Divino",
        "hebrew": "בן האלהים",
        "aramaic": "ܒܪ ܐܠܗܐ",
        "phoenician": "𐤁𐤍 𐤀𐤋𐤄𐤉𐤌",
        "greek": "Υἱὸς Θεοῦ"
    },
    {
        "spanish": "Dios de Abraham",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, Abraham",
        "hebrew": "אל אברהם",
        "aramaic": "ܐܠ ܕܐܒܪܗܡ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤀𐤁𐤓𐤄𐤌",
        "greek": "Θεὸς Ἀβραάμ"
    },
    {
        "spanish": "Dios de Isaac",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, Isaac",
        "hebrew": "אל יצחק",
        "aramaic": "ܐܠ ܕܝܨܚܩ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤉𐤑𐤇𐤒",
        "greek": "Θεὸς Ἰσαάκ"
    },
    {
        "spanish": "Dios de Jacob",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, Jacob",
        "hebrew": "אל יעקב",
        "aramaic": "ܐܠ ܕܝܥܩܘܒ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤉𐤏𐤒𐤁",
        "greek": "Θεὸς Ἰακώβ"
    },
    {
        "spanish": "Señor Jehová",
        "description": "Autoridad Eterno.",
        "meaning": "Gobernante, Eterno",
        "hebrew": "אדני יהוה",
        "aramaic": "ܡܪܝܐ ܝܗܘܗ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤉𐤄𐤅𐤄",
        "greek": "Κύριος Κύριος"
    },
    {
        "spanish": "Jehová Dios Altísimo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אל עליון",
        "aramaic": "ܝܗܘܗ ܐܠ ܥܠܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋 𐤏𐤋𐤉𐤅𐤍",
        "greek": "Κύριος Θεὸς Ὑψίστου"
    },
    {
        "spanish": "Jehová Dios eterno",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, eterno",
        "hebrew": "יהוה אל עולם",
        "aramaic": "ܝܗܘܗ ܐܠ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Θεὸς Αἰώνιος"
    },
    {
        "spanish": "Jehová Dios fuerte",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, fuerte",
        "hebrew": "יהוה אל גיבור",
        "aramaic": "ܝܗܘܗ ܐܠ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Θεὸς ἰσχυρός"
    },
    {
        "spanish": "Jehová Dios viviente",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, viviente",
        "hebrew": "יהוה אל חי",
        "aramaic": "ܝܗܘܗ ܐܠ ܚܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤇𐤉",
        "greek": "Κύριος Θεὸς ζῶν"
    },
    {
        "spanish": "Jehová Dios verdadero",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, verdadero",
        "hebrew": "יהוה אל אמת",
        "aramaic": "ܝܗܘܗ ܐܠ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤀𐤌𐤕",
        "greek": "Κύριος Θεὸς ἀληθινός"
    },
    {
        "spanish": "Jehová Dios de gloria",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, gloria",
        "hebrew": "יהוה אל הכבוד",
        "aramaic": "ܝܗܘܗ ܐܠ ܕܫܘܒܚܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Θεὸς τῆς δόξης"
    },
    {
        "spanish": "Jehová Dios de justicia",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, justicia",
        "hebrew": "יהוה אל הצדק",
        "aramaic": "ܝܗܘܗ ܐܠ ܕܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉 𐤑𐤃𐤒",
        "greek": "Κύριος Θεὸς δικαιοσύνης"
    },
    {
        "spanish": "Jehová Dios de misericordia",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, misericordia",
        "hebrew": "יהוה אל החסד",
        "aramaic": "ܝܗܘܗ ܐܠ ܕܪܚܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉 𐤇𐤎𐤃",
        "greek": "Κύριος Θεὸς ἐλέους"
    },
    {
        "spanish": "Jehová Dios de compasión",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, compasión",
        "hebrew": "יהוה אל הרחמים",
        "aramaic": "ܝܗܘܗ ܐܠ ܕܪܚܡܝܢ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉 𐤓𐤇𐤌",
        "greek": "Κύριος Θεὸς οἰκτιρμοῦ"
    },
    {
        "spanish": "Jehová Dios santo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, santo",
        "hebrew": "יהוה אל קדוש",
        "aramaic": "ܝܗܘܗ ܐܠ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔",
        "greek": "Κύριος Θεὸς ἅγιος"
    },
    {
        "spanish": "Jehová Dios grande",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, grande",
        "hebrew": "יהוה אל גדול",
        "aramaic": "ܝܗܘܗ ܐܠ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Θεὸς μέγας"
    },
    {
        "spanish": "Jehová Dios poderoso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, poderoso",
        "hebrew": "יהוה אל גיבור",
        "aramaic": "ܝܗܘܗ ܐܠ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Θεὸς κραταιός"
    },
    {
        "spanish": "Jehová Dios terrible",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, terrible",
        "hebrew": "יהוה אל נורא",
        "aramaic": "ܝܗܘܗ ܐܠ ܕܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤍𐤅𐤓𐤀",
        "greek": "Κύριος Θεὸς φοβερός"
    },
    {
        "spanish": "Jehová Dios celoso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, celoso",
        "hebrew": "יהוה אל קנא",
        "aramaic": "ܝܗܘܗ ܐܠ ܩܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤍𐤀",
        "greek": "Κύριος Θεὸς ζηλωτής"
    },
    {
        "spanish": "Jehová Dios fiel",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, fiel",
        "hebrew": "יהוה אל נאמן",
        "aramaic": "ܝܗܘܗ ܐܠ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤌𐤍",
        "greek": "Κύριος Θεὸς πιστός"
    },
    {
        "spanish": "Jehová Dios justo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, justo",
        "hebrew": "יהוה אל צדיק",
        "aramaic": "ܝܗܘܗ ܐܠ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒",
        "greek": "Κύριος Θεὸς δίκαιος"
    },
    {
        "spanish": "Jehová Dios bueno",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, bueno",
        "hebrew": "יהוה אל טוב",
        "aramaic": "ܝܗܘܗ ܐܠ ܛܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤈𐤅𐤁",
        "greek": "Κύριος Θεὸς ἀγαθός"
    },
    {
        "spanish": "Jehová Dios misericordioso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, misericordioso",
        "hebrew": "יהוה אל חסד",
        "aramaic": "ܝܗܘܗ ܐܠ ܪܚܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤇𐤎𐤃",
        "greek": "Κύριος Θεὸς ἐλεήμων"
    },
    {
        "spanish": "Jehová Dios compasivo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, compasivo",
        "hebrew": "יהוה אל רחום",
        "aramaic": "ܝܗܘܗ ܐܠ ܪܚܝܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤇𐤌",
        "greek": "Κύριος Θεὸς οἰκτίρμων"
    },
    {
        "spanish": "Jehová Dios paciente",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, paciente",
        "hebrew": "יהוה אל ארך אפים",
        "aramaic": "ܝܗܘܗ ܐܠ ܐܪܟ ܐܦܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤓𐤊",
        "greek": "Κύριος Θεὸς μακρόθυμος"
    },
    {
        "spanish": "Jehová Dios de paz",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, paz",
        "hebrew": "יהוה אל השלום",
        "aramaic": "ܝܗܘܗ ܐܠ ܕܫܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤔𐤋𐤅𐤌",
        "greek": "Κύριος Θεὸς εἰρήνης"
    },
    {
        "spanish": "Aarón",
        "description": "Primer sumo sacerdote de Israel, hermano de Moisés",
        "meaning": "Monte de fuerza, iluminado",
        "hebrew": "אהרן",
        "aramaic": "ܐܗܪܘܢ",
        "phoenician": "𐤀𐤄𐤓𐤍",
        "greek": "Ἀαρών"
    },
    {
        "spanish": "Abel",
        "description": "Segundo hijo de Adán y Eva, asesinado por Caín",
        "meaning": "Aliento, vanidad",
        "hebrew": "הבל",
        "aramaic": "ܗܒܠ",
        "phoenician": "𐤄𐤁𐤋",
        "greek": "Ἄβελ"
    },
    {
        "spanish": "Abigail",
        "description": "Esposa del rey David, conocida por su sabiduría",
        "meaning": "Padre de alegría",
        "hebrew": "אביגיל",
        "aramaic": "ܐܒܝܓܝܠ",
        "phoenician": "𐤀𐤁𐤉𐤂𐤉𐤋",
        "greek": "Αβιγαΐλ"
    },
    {
        "spanish": "Abraham",
        "description": "Patriarca de Israel, padre de la fe",
        "meaning": "Padre de multitudes",
        "hebrew": "אברהם",
        "aramaic": "ܐܒܪܗܡ",
        "phoenician": "𐤀𐤁𐤓𐤄𐤌",
        "greek": "Ἀβραάμ"
    },
    {
        "spanish": "Adán",
        "description": "Primer hombre creado por el Creador",
        "meaning": "Hombre, ser humano",
        "hebrew": "אדם",
        "aramaic": "ܐܕܡ",
        "phoenician": "𐤀𐤃𐤌",
        "greek": "Ἀδάμ"
    },
    {
        "spanish": "Andrés",
        "description": "Apóstol del Salvador, hermano de Pedro",
        "meaning": "Hombre valiente",
        "hebrew": "אנדראס",
        "aramaic": "ܐܢܕܪܐܣ",
        "phoenician": "𐤀𐤍𐤃𐤓𐤀𐤎",
        "greek": "Ἀνδρέας"
    },
    {
        "spanish": "Aod",
        "description": "Juez de Israel que liberó al pueblo",
        "meaning": "Hombre de guerra",
        "hebrew": "אהוד",
        "aramaic": "ܐܗܘܕ",
        "phoenician": "𐤀𐤄𐤅𐤃",
        "greek": "Αὼδ"
    },
    {
        "spanish": "Arfaxad",
        "description": "Hijo de Sem, ancestro de Abraham",
        "meaning": "Fortaleza",
        "hebrew": "ארפכשד",
        "aramaic": "ܐܪܦܟܫܕ",
        "phoenician": "𐤀𐤓𐤐𐤊𐤔𐤃",
        "greek": "Ἀρφαξάδ"
    },
    {
        "spanish": "Aser",
        "description": "Hijo de Jacob, una de las doce tribus",
        "meaning": "Feliz, bendito",
        "hebrew": "אשר",
        "aramaic": "ܐܫܪ",
        "phoenician": "𐤀𐤔𐤓",
        "greek": "Ἀσήρ"
    },
    {
        "spanish": "Barac",
        "description": "Juez de Israel que venció a los cananeos",
        "meaning": "Relámpago",
        "hebrew": "ברק",
        "aramaic": "ܒܪܩ",
        "phoenician": "𐤁𐤓𐤒",
        "greek": "Βαράκ"
    },
    {
        "spanish": "Bartolomé",
        "description": "Apóstol del Salvador, también conocido como Natanael",
        "meaning": "Hijo de Tolmai",
        "hebrew": "בר תלמי",
        "aramaic": "ܒܪ ܬܠܡܝ",
        "phoenician": "𐤁𐤓𐤕𐤋𐤌𐤀𐤉",
        "greek": "Βαρθολομαῖος"
    },
    {
        "spanish": "Benjamín",
        "description": "Hijo menor de Jacob, progenitor de la tribu",
        "meaning": "Hijo de la diestra",
        "hebrew": "בנימין",
        "aramaic": "ܒܢܝܡܝܢ",
        "phoenician": "𐤁𐤍𐤉𐤌𐤉𐤍",
        "greek": "Βενιαμίν"
    },
    {
        "spanish": "Bernabé",
        "description": "Compañero de Pablo en sus viajes misioneros",
        "meaning": "Hijo de consolación",
        "hebrew": "בר נבא",
        "aramaic": "ܒܪ ܢܒܐ",
        "phoenician": "𐤁𐤓𐤍𐤁𐤀",
        "greek": "Βαρνάβας"
    },
    {
        "spanish": "Betsabé",
        "description": "Esposa del rey David, madre de Salomón",
        "meaning": "Hija del juramento",
        "hebrew": "בת שבע",
        "aramaic": "ܒܬ ܫܒܥ",
        "phoenician": "𐤁𐤕𐤔𐤁𐤏",
        "greek": "Βηθσαβεέ"
    },
    {
        "spanish": "Bilha",
        "description": "Sierva de Raquel, madre de Dan y Neftalí",
        "meaning": "Tímida",
        "hebrew": "בלהה",
        "aramaic": "ܒܠܗܐ",
        "phoenician": "𐤁𐤋𐤄𐤄",
        "greek": "Βαλλά"
    },
    {
        "spanish": "Boaz",
        "description": "Esposo de Rut, pariente redentor",
        "meaning": "En él hay fuerza",
        "hebrew": "בעז",
        "aramaic": "ܒܥܙ",
        "phoenician": "𐤁𐤏𐤆",
        "greek": "Βοόζ"
    },
    {
        "spanish": "Caleb",
        "description": "Espía fiel, uno de los que entró en Canaán",
        "meaning": "Perro, fiel",
        "hebrew": "כלב",
        "aramaic": "ܟܠܒ",
        "phoenician": "𐤊𐤋𐤁",
        "greek": "Χάλεβ"
    },
    {
        "spanish": "Cam",
        "description": "Hijo de Noé, padre de los cananeos",
        "meaning": "Calor, oscuro",
        "hebrew": "חם",
        "aramaic": "ܚܡ",
        "phoenician": "𐤇𐤌",
        "greek": "Χαμ"
    },
    {
        "spanish": "Caín",
        "description": "Primer hijo de Adán y Eva, asesinó a su hermano",
        "meaning": "Adquirido, forjado",
        "hebrew": "קין",
        "aramaic": "ܩܝܢ",
        "phoenician": "𐤒𐤉𐤍",
        "greek": "Κάϊν"
    },
    {
        "spanish": "Dalila",
        "description": "Traicionó a Sansón por los filisteos",
        "meaning": "Deseo, amada",
        "hebrew": "דלילה",
        "aramaic": "ܕܠܝܠܐ",
        "phoenician": "𐤃𐤋𐤉𐤋𐤄",
        "greek": "Δαλιδά"
    },
    {
        "spanish": "Dan",
        "description": "Hijo de Jacob, una de las doce tribus",
        "meaning": "Juez",
        "hebrew": "דן",
        "aramaic": "ܕܢ",
        "phoenician": "𐤃𐤍",
        "greek": "Δάν"
    },
    {
        "spanish": "Daniel",
        "description": "Profeta en la corte de Babilonia, interpretó sueños",
        "meaning": "El Juez es mi juez",
        "hebrew": "דניאל",
        "aramaic": "ܕܢܝܐܠ",
        "phoenician": "𐤃𐤍𐤉𐤀𐤋",
        "greek": "Δανιήλ"
    },
    {
        "spanish": "David",
        "description": "Rey de Israel, mató a Goliat, autor de salmos",
        "meaning": "Amado",
        "hebrew": "דוד",
        "aramaic": "ܕܘܕ",
        "phoenician": "𐤃𐤅𐤃",
        "greek": "Δαυίδ"
    },
    {
        "spanish": "Dina",
        "description": "Hija de Jacob y Lea",
        "meaning": "Juzgada, vindicada",
        "hebrew": "דינה",
        "aramaic": "ܕܝܢܗ",
        "phoenician": "𐤃𐤉𐤍𐤄",
        "greek": "Δίνα"
    },
    {
        "spanish": "Dios",
        "description": "Creador del universo",
        "meaning": "Divino",
        "hebrew": "אלהים",
        "aramaic": "ܐܠܗܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤊",
        "greek": "Θεός"
    },
    {
        "spanish": "Dios Altísimo eterno",
        "description": "Ser Supremo eterno sobre todo",
        "meaning": "Divino, Altísimo, eterno",
        "hebrew": "אלהים עליון עולם",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤏𐤅𐤋𐤌",
        "greek": "Θεός Ὑψίστος Αἰώνιος"
    },
    {
        "spanish": "Dios Altísimo exaltado",
        "description": "Ser Supremo elevado y glorioso",
        "meaning": "Divino, Altísimo, exaltado",
        "hebrew": "אלהים עליון",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍",
        "greek": "Θεός Ὑψίστος"
    },
    {
        "spanish": "Dios Altísimo fiel",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, Altísimo, fiel",
        "hebrew": "אלהים עליון נאמן",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤀𐤌𐤍",
        "greek": "Θεός Ὑψίστος πιστός"
    },
    {
        "spanish": "Dios Altísimo glorioso",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, Altísimo, glorioso",
        "hebrew": "אלהים עליון מכובד",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤊𐤁𐤅𐤃",
        "greek": "Θεός Ὑψίστος ἔνδοξος"
    },
    {
        "spanish": "Dios Altísimo grande",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, Altísimo, grande",
        "hebrew": "אלהים עליון גדול",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤂𐤃𐤅𐤋",
        "greek": "Θεός Ὑψίστος μέγας"
    },
    {
        "spanish": "Dios Altísimo justo",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, Altísimo, justo",
        "hebrew": "אלהים עליון צדיק",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤑𐤃𐤒",
        "greek": "Θεός Ὑψίστος δίκαιος"
    },
    {
        "spanish": "Dios Altísimo poderoso",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, Altísimo, poderoso",
        "hebrew": "אלהים עליון גיבור",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤂𐤁𐤅𐤓",
        "greek": "Θεός Ὑψίστος κραταιός"
    },
    {
        "spanish": "Dios Altísimo santo",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, Altísimo, santo",
        "hebrew": "אלהים עליון קדוש",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤒𐤃𐤔",
        "greek": "Θεός Ὑψίστος Ἅγιος"
    },
    {
        "spanish": "Dios Altísimo verdadero",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, Altísimo, verdadero",
        "hebrew": "אלהים עליון אמת",
        "aramaic": "ܐܠܗܐ ܥܠܝܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤀𐤌𐤕",
        "greek": "Θεός Ὑψίστος ἀληθινός"
    },
    {
        "spanish": "Dios Creador",
        "description": "Ser Supremo Hacedor de todo",
        "meaning": "Divino, Creador",
        "hebrew": "אלהים בורא",
        "aramaic": "ܐܠܗܐ ܒܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀",
        "greek": "Θεός Κτίστης"
    },
    {
        "spanish": "Dios Creador eterno",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, eterno",
        "hebrew": "אלהים בורא עולם",
        "aramaic": "ܐܠܗܐ ܒܪܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤏𐤅𐤋𐤌",
        "greek": "Θεός Κτίστης Αἰώνιος"
    },
    {
        "spanish": "Dios Creador exaltado",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, exaltado",
        "hebrew": "אלהים בורא",
        "aramaic": "ܐܠܗܐ ܒܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤓𐤅𐤌",
        "greek": "Θεός Κτίστης"
    },
    {
        "spanish": "Dios Creador fiel",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, fiel",
        "hebrew": "אלהים בורא נאמן",
        "aramaic": "ܐܠܗܐ ܒܪܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤀𐤌𐤍",
        "greek": "Θεός Κτίστης πιστός"
    },
    {
        "spanish": "Dios Creador glorioso",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, glorioso",
        "hebrew": "אלהים בורא מכובד",
        "aramaic": "ܐܠܗܐ ܒܪܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤊𐤁𐤅𐤃",
        "greek": "Θεός Κτίστης ἔνδοξος"
    },
    {
        "spanish": "Dios Creador grande",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, grande",
        "hebrew": "אלהים בורא גדול",
        "aramaic": "ܐܠܗܐ ܒܪܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤂𐤃𐤅𐤋",
        "greek": "Θεός Κτίστης μέγας"
    },
    {
        "spanish": "Dios Creador justo",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, justo",
        "hebrew": "אלהים בורא צדיק",
        "aramaic": "ܐܠܗܐ ܒܪܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤑𐤃𐤒",
        "greek": "Θεός Κτίστης δίκαιος"
    },
    {
        "spanish": "Dios Creador poderoso",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, poderoso",
        "hebrew": "אלהים בורא גיבור",
        "aramaic": "ܐܠܗܐ ܒܪܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤂𐤁𐤅𐤓",
        "greek": "Θεός Κτίστης κραταιός"
    },
    {
        "spanish": "Dios Creador santo",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, santo",
        "hebrew": "אלהים בורא קדוש",
        "aramaic": "ܐܠܗܐ ܒܪܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤒𐤃𐤔",
        "greek": "Θεός Κτίστης Ἅγιος"
    },
    {
        "spanish": "Dios Creador verdadero",
        "description": "Ser Supremo Hacedor",
        "meaning": "Divino, Creador, verdadero",
        "hebrew": "אלהים בורא אמת",
        "aramaic": "ܐܠܗܐ ܒܪܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤁𐤓𐤀 𐤀𐤌𐤕",
        "greek": "Θεός Κτίστης ἀληθινός"
    },
    {
        "spanish": "Dios Justicia",
        "description": "Divino Rectitud.",
        "meaning": "Divino, Justicia",
        "hebrew": "אלהים צדק",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒",
        "greek": "Θεός δικαιοσύνη"
    },
    {
        "spanish": "Dios Justicia eterna",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, Justicia, eterna",
        "hebrew": "אלהים צדק",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤏𐤅𐤋𐤌",
        "greek": "Θεός δικαιοσύνη"
    },
    {
        "spanish": "Dios Justicia fiel",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, Justicia, fiel",
        "hebrew": "אלהים צדק נאמן",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤀𐤌𐤍",
        "greek": "Θεός δικαιοσύνη πιστός"
    },
    {
        "spanish": "Dios Justicia gloriosa",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, Justicia, gloriosa",
        "hebrew": "אלהים צדק",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤊𐤁𐤅𐤃",
        "greek": "Θεός δικαιοσύνη"
    },
    {
        "spanish": "Dios Justicia grande",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, Justicia, grande",
        "hebrew": "אלהים צדק גדול",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤂𐤃𐤅𐤋",
        "greek": "Θεός δικαιοσύνη μέγας"
    },
    {
        "spanish": "Dios Justicia perfecta",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, Justicia, perfecta",
        "hebrew": "אלהים צדק",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤕𐤌",
        "greek": "Θεός δικαιοσύνη"
    },
    {
        "spanish": "Dios Justicia poderosa",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, Justicia, poderosa",
        "hebrew": "אלהים צדק כח",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤂𐤁𐤅𐤓",
        "greek": "Θεός δικαιοσύνη δύναμις"
    },
    {
        "spanish": "Dios Justicia santa",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, Justicia, santa",
        "hebrew": "אלהים צדק",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤒𐤃𐤔",
        "greek": "Θεός δικαιοσύνη"
    },
    {
        "spanish": "Dios Justicia verdadera",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, Justicia, verdadera",
        "hebrew": "אלהים צדק אמת",
        "aramaic": "ܐܠܗܐ ܨܕܩܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤀𐤌𐤕",
        "greek": "Θεός δικαιοσύνη ἀλήθεια"
    },
    {
        "spanish": "Dios Pastor",
        "description": "Divino Cuidador.",
        "meaning": "Divino, Pastor",
        "hebrew": "אלהים רעה",
        "aramaic": "ܐܠܗܐ ܪܥܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄",
        "greek": "Θεός Ποιμήν"
    },
    {
        "spanish": "Dios Pastor eterno",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, Pastor, eterno",
        "hebrew": "אלהים רעה עולם",
        "aramaic": "ܐܠܗܐ ܪܥܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤏𐤅𐤋𐤌",
        "greek": "Θεός Ποιμήν Αἰώνιος"
    },
    {
        "spanish": "Dios Pastor fiel",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, Pastor, fiel",
        "hebrew": "אלהים רעה נאמן",
        "aramaic": "ܐܠܗܐ ܪܥܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤀𐤌𐤍",
        "greek": "Θεός Ποιμήν πιστός"
    },
    {
        "spanish": "Dios Pastor glorioso",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, Pastor, glorioso",
        "hebrew": "אלהים רעה מכובד",
        "aramaic": "ܐܠܗܐ ܪܥܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Θεός Ποιμήν ἔνδοξος"
    },
    {
        "spanish": "Dios Pastor grande",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, Pastor, grande",
        "hebrew": "אלהים רעה גדול",
        "aramaic": "ܐܠܗܐ ܪܥܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤂𐤃𐤅𐤋",
        "greek": "Θεός Ποιμήν μέγας"
    },
    {
        "spanish": "Dios Pastor justo",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, Pastor, justo",
        "hebrew": "אלהים רעה צדיק",
        "aramaic": "ܐܠܗܐ ܪܥܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤑𐤃𐤒",
        "greek": "Θεός Ποιμήν δίκαιος"
    },
    {
        "spanish": "Dios Pastor poderoso",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, Pastor, poderoso",
        "hebrew": "אלהים רעה גיבור",
        "aramaic": "ܐܠܗܐ ܪܥܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Θεός Ποιμήν κραταιός"
    },
    {
        "spanish": "Dios Pastor santo",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, Pastor, santo",
        "hebrew": "אלהים רעה קדוש",
        "aramaic": "ܐܠܗܐ ܪܥܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤒𐤃𐤔",
        "greek": "Θεός Ποιμήν Ἅγιος"
    },
    {
        "spanish": "Dios Pastor verdadero",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, Pastor, verdadero",
        "hebrew": "אלהים רעה אמת",
        "aramaic": "ܐܠܗܐ ܪܥܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤀𐤌𐤕",
        "greek": "Θεός Ποιμήν ἀληθινός"
    },
    {
        "spanish": "Dios Redentor",
        "description": "Divino Rescatador.",
        "meaning": "Divino, Redentor",
        "hebrew": "אלהים גואל",
        "aramaic": "ܐܠܗܐ ܓܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋",
        "greek": "Θεός Λυτρωτής"
    },
    {
        "spanish": "Dios Redentor eterno",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, Redentor, eterno",
        "hebrew": "אלהים גואל עולם",
        "aramaic": "ܐܠܗܐ ܓܠܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤏𐤅𐤋𐤌",
        "greek": "Θεός Λυτρωτής Αἰώνιος"
    },
    {
        "spanish": "Dios Redentor fiel",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, Redentor, fiel",
        "hebrew": "אלהים גואל נאמן",
        "aramaic": "ܐܠܗܐ ܓܠܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤀𐤌𐤍",
        "greek": "Θεός Λυτρωτής πιστός"
    },
    {
        "spanish": "Dios Redentor glorioso",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, Redentor, glorioso",
        "hebrew": "אלהים גואל מכובד",
        "aramaic": "ܐܠܗܐ ܓܠܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤊𐤁𐤅𐤃",
        "greek": "Θεός Λυτρωτής ἔνδοξος"
    },
    {
        "spanish": "Dios Redentor grande",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, Redentor, grande",
        "hebrew": "אלהים גואל גדול",
        "aramaic": "ܐܠܗܐ ܓܠܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤂𐤃𐤅𐤋",
        "greek": "Θεός Λυτρωτής μέγας"
    },
    {
        "spanish": "Dios Redentor justo",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, Redentor, justo",
        "hebrew": "אלהים גואל צדיק",
        "aramaic": "ܐܠܗܐ ܓܠܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤑𐤃𐤒",
        "greek": "Θεός Λυτρωτής δίκαιος"
    },
    {
        "spanish": "Dios Redentor poderoso",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, Redentor, poderoso",
        "hebrew": "אלהים גואל גיבור",
        "aramaic": "ܐܠܗܐ ܓܠܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤂𐤁𐤅𐤓",
        "greek": "Θεός Λυτρωτής κραταιός"
    },
    {
        "spanish": "Dios Redentor santo",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, Redentor, santo",
        "hebrew": "אלהים גואל קדוש",
        "aramaic": "ܐܠܗܐ ܓܠܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤒𐤃𐤔",
        "greek": "Θεός Λυτρωτής Ἅγιος"
    },
    {
        "spanish": "Dios Redentor verdadero",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, Redentor, verdadero",
        "hebrew": "אלהים גואל אמת",
        "aramaic": "ܐܠܗܐ ܓܠܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤀𐤌𐤕",
        "greek": "Θεός Λυτρωτής ἀληθινός"
    },
    {
        "spanish": "Dios Rey",
        "description": "Divino Soberano.",
        "meaning": "Divino, Gobernante",
        "hebrew": "אלהים מלך",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊",
        "greek": "Θεός Βασιλεύς"
    },
    {
        "spanish": "Dios Rey eterno",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, Gobernante, eterno",
        "hebrew": "אלהים מלך עולם",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤏𐤅𐤋𐤌",
        "greek": "Θεός Βασιλεύς Αἰώνιος"
    },
    {
        "spanish": "Dios Rey fiel",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, Gobernante, fiel",
        "hebrew": "אלהים מלך נאמן",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤀𐤌𐤍",
        "greek": "Θεός Βασιλεύς πιστός"
    },
    {
        "spanish": "Dios Rey glorioso",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, Gobernante, glorioso",
        "hebrew": "אלהים מלך מכובד",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤊𐤁𐤅𐤃",
        "greek": "Θεός Βασιλεύς ἔνδοξος"
    },
    {
        "spanish": "Dios Rey grande",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, Gobernante, grande",
        "hebrew": "אלהים מלך גדול",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤂𐤃𐤅𐤋",
        "greek": "Θεός Βασιλεύς μέγας"
    },
    {
        "spanish": "Dios Rey justo",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, Gobernante, justo",
        "hebrew": "אלהים מלך צדיק",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤑𐤃𐤒",
        "greek": "Θεός Βασιλεύς δίκαιος"
    },
    {
        "spanish": "Dios Rey poderoso",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, Gobernante, poderoso",
        "hebrew": "אלהים מלך גיבור",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤂𐤁𐤅𐤓",
        "greek": "Θεός Βασιλεύς κραταιός"
    },
    {
        "spanish": "Dios Rey santo",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, Gobernante, santo",
        "hebrew": "אלהים מלך קדוש",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤒𐤃𐤔",
        "greek": "Θεός Βασιλεύς Ἅγιος"
    },
    {
        "spanish": "Dios Rey verdadero",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, Gobernante, verdadero",
        "hebrew": "אלהים מלך אמת",
        "aramaic": "ܐܠܗܐ ܡܠܟܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤀𐤌𐤕",
        "greek": "Θεός Βασιλεύς ἀληθινός"
    },
    {
        "spanish": "Dios Salvador",
        "description": "Divino Libertador.",
        "meaning": "Divino, Salvador",
        "hebrew": "אלהים ישועה",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏",
        "greek": "Θεός Σωτήρ"
    },
    {
        "spanish": "Dios Salvador eterno",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, Salvador, eterno",
        "hebrew": "אלהים ישועה עולם",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤏𐤅𐤋𐤌",
        "greek": "Θεός Σωτήρ Αἰώνιος"
    },
    {
        "spanish": "Dios Salvador fiel",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, Salvador, fiel",
        "hebrew": "אלהים ישועה נאמן",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤀𐤌𐤍",
        "greek": "Θεός Σωτήρ πιστός"
    },
    {
        "spanish": "Dios Salvador glorioso",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, Salvador, glorioso",
        "hebrew": "אלהים ישועה מכובד",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤊𐤁𐤅𐤃",
        "greek": "Θεός Σωτήρ ἔνδοξος"
    },
    {
        "spanish": "Dios Salvador grande",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, Salvador, grande",
        "hebrew": "אלהים ישועה גדול",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤂𐤃𐤅𐤋",
        "greek": "Θεός Σωτήρ μέγας"
    },
    {
        "spanish": "Dios Salvador justo",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, Salvador, justo",
        "hebrew": "אלהים ישועה צדיק",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤑𐤃𐤒",
        "greek": "Θεός Σωτήρ δίκαιος"
    },
    {
        "spanish": "Dios Salvador poderoso",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, Salvador, poderoso",
        "hebrew": "אלהים ישועה גיבור",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤂𐤁𐤅𐤓",
        "greek": "Θεός Σωτήρ κραταιός"
    },
    {
        "spanish": "Dios Salvador santo",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, Salvador, santo",
        "hebrew": "אלהים ישועה קדוש",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤒𐤃𐤔",
        "greek": "Θεός Σωτήρ Ἅγιος"
    },
    {
        "spanish": "Dios Salvador verdadero",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, Salvador, verdadero",
        "hebrew": "אלהים ישועה אמת",
        "aramaic": "ܐܠܗܐ ܝܫܘܥܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤀𐤌𐤕",
        "greek": "Θεός Σωτήρ ἀληθινός"
    },
    {
        "spanish": "Dios Santo",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo",
        "hebrew": "אלהים קדוש",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔",
        "greek": "Θεός Ἅγιος"
    },
    {
        "spanish": "Dios Santo eterno",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo, eterno",
        "hebrew": "אלהים קדוש עולם",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤏𐤅𐤋𐤌",
        "greek": "Θεός Ἅγιος Αἰώνιος"
    },
    {
        "spanish": "Dios Santo fiel",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo, fiel",
        "hebrew": "אלהים קדוש נאמן",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤀𐤌𐤍",
        "greek": "Θεός Ἅγιος πιστός"
    },
    {
        "spanish": "Dios Santo glorioso",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo, glorioso",
        "hebrew": "אלהים קדוש מכובד",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤊𐤁𐤅𐤃",
        "greek": "Θεός Ἅγιος ἔνδοξος"
    },
    {
        "spanish": "Dios Santo grande",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo, grande",
        "hebrew": "אלהים קדוש גדול",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤂𐤃𐤅𐤋",
        "greek": "Θεός Ἅγιος μέγας"
    },
    {
        "spanish": "Dios Santo justo",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo, justo",
        "hebrew": "אלהים קדוש צדיק",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤑𐤃𐤒",
        "greek": "Θεός Ἅγιος δίκαιος"
    },
    {
        "spanish": "Dios Santo poderoso",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo, poderoso",
        "hebrew": "אלהים קדוש גיבור",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤂𐤁𐤅𐤓",
        "greek": "Θεός Ἅγιος κραταιός"
    },
    {
        "spanish": "Dios Santo temible",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo, temible",
        "hebrew": "אלהים קדוש",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤉𐤓𐤀",
        "greek": "Θεός Ἅγιος"
    },
    {
        "spanish": "Dios Santo verdadero",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, Santo, verdadero",
        "hebrew": "אלהים קדוש אמת",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤀𐤌𐤕",
        "greek": "Θεός Ἅγιος ἀληθινός"
    },
    {
        "spanish": "Dios de Jerusalén",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, Jerusalén",
        "hebrew": "אלהים אמת",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤓𐤅𐤔𐤋𐤌",
        "greek": "Θεός ἀληθινός"
    },
    {
        "spanish": "Dios de Judá",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, Judá",
        "hebrew": "אלהים אמת",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤄𐤅𐤃𐤄",
        "greek": "Θεός ἀληθινός"
    },
    {
        "spanish": "Dios de amor",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, amor",
        "hebrew": "אלהים אמת אהבה",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܚܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤀𐤄𐤁",
        "greek": "Θεός ἀληθινός ἀγάπη"
    },
    {
        "spanish": "Dios de compasión",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, compasión",
        "hebrew": "אלהים אמת רחמים",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܪܚܡܝܢ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤓𐤇𐤌",
        "greek": "Θεός ἀληθινός οἰκτιρμός"
    },
    {
        "spanish": "Dios de conocimiento",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, conocimiento",
        "hebrew": "אלהים אמת דעת",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܝܕܥܬܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤃𐤏𐤕",
        "greek": "Θεός ἀληθινός γνῶσις"
    },
    {
        "spanish": "Dios de entendimiento",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, entendimiento",
        "hebrew": "אלהים אמת בינה",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܬܒܝܬܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤁𐤉𐤍𐤄",
        "greek": "Θεός ἀληθινός σύνεσις"
    },
    {
        "spanish": "Dios de esperanza",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, esperanza",
        "hebrew": "אלהים אמת תקוה",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܬܝܒܘܬܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤕𐤒𐤅𐤄",
        "greek": "Θεός ἀληθινός ἐλπίς"
    },
    {
        "spanish": "Dios de fortaleza",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, fortaleza",
        "hebrew": "אלהים אמת עוז",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܥܘܙܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤏𐤆",
        "greek": "Θεός ἀληθινός ὀχύρωμα"
    },
    {
        "spanish": "Dios de gracia",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, gracia",
        "hebrew": "אלהים אמת חן",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܚܢܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤇𐤍",
        "greek": "Θεός ἀληθινός χάρις"
    },
    {
        "spanish": "Dios de justicia",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, justicia",
        "hebrew": "אלהים אמת צדק",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܨܕܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤑𐤃𐤒",
        "greek": "Θεός ἀληθινός δικαιοσύνη"
    },
    {
        "spanish": "Dios de la tierra",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, tierra",
        "hebrew": "אלהים אמת ארץ",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܐܪܥܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤀𐤓𐤑",
        "greek": "Θεός ἀληθινός γῆ"
    },
    {
        "spanish": "Dios de los ejércitos",
        "description": "Ser Supremo de las huestes celestiales",
        "meaning": "Divino, ejércitos",
        "hebrew": "אלהים אמת קנא צבאות",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα"
    },
    {
        "spanish": "Dios de los ejércitos eterno",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, eterno",
        "hebrew": "אלהים אמת קנא צבאות עולם",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤏𐤅𐤋𐤌",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα Αἰώνιος"
    },
    {
        "spanish": "Dios de los ejércitos exaltado",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, exaltado",
        "hebrew": "אלהים אמת קנא צבאות",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤓𐤅𐤌",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα"
    },
    {
        "spanish": "Dios de los ejércitos fiel",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, fiel",
        "hebrew": "אלהים אמת קנא צבאות נאמן",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤀𐤌𐤍",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα πιστός"
    },
    {
        "spanish": "Dios de los ejércitos glorioso",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, glorioso",
        "hebrew": "אלהים אמת קנא צבאות מכובד",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤊𐤁𐤅𐤃",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα ἔνδοξος"
    },
    {
        "spanish": "Dios de los ejércitos grande",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, grande",
        "hebrew": "אלהים אמת קנא צבאות גדול",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤂𐤃𐤅𐤋",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα μέγας"
    },
    {
        "spanish": "Dios de los ejércitos justo",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, justo",
        "hebrew": "אלהים אמת קנא צבאות צדיק",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤑𐤃𐤒",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα δίκαιος"
    },
    {
        "spanish": "Dios de los ejércitos poderoso",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, poderoso",
        "hebrew": "אלהים אמת קנא צבאות גיבור",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤂𐤁𐤅𐤓",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα κραταιός"
    },
    {
        "spanish": "Dios de los ejércitos santo",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, santo",
        "hebrew": "אלהים אמת קנא צבאות קדוש",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤒𐤃𐤔",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα Ἅγιος"
    },
    {
        "spanish": "Dios de los ejércitos verdadero",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, ejércitos, verdadero",
        "hebrew": "אלהים אמת קנא צבאות אמת",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤀𐤌𐤕",
        "greek": "Θεός ἀληθινός ζηλωτής στρατεύματα ἀληθινός"
    },
    {
        "spanish": "Dios de luz",
        "description": "Ser Supremo de luminosidad perfecta",
        "meaning": "Divino, luz",
        "hebrew": "אלהים אמת אור",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܢܗܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤀𐤅𐤓",
        "greek": "Θεός ἀληθινός φῶς"
    },
    {
        "spanish": "Dios de misericordia",
        "description": "Ser Supremo compasivo y amoroso",
        "meaning": "Divino, misericordia",
        "hebrew": "אלהים אמת חסד",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܪܚܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤇𐤎𐤃",
        "greek": "Θεός ἀληθινός ἔλεος"
    },
    {
        "spanish": "Dios de misericordia eterna",
        "description": "Ser Supremo fiel en todo",
        "meaning": "Divino, misericordia, eterna",
        "hebrew": "אלהים אמת חסד",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܪܚܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤇𐤎𐤃 𐤏𐤅𐤋𐤌",
        "greek": "Θεός ἀληθινός ἔλεος"
    },
    {
        "spanish": "Dios de paz",
        "description": "Ser Supremo de armonía perfecta",
        "meaning": "Divino, paz",
        "hebrew": "אלהים אמת שלום",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܫܠܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤔𐤋𐤅𐤌",
        "greek": "Θεός ἀληθινός εἰρήνη"
    },
    {
        "spanish": "Dios de poder",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, poder",
        "hebrew": "אלהים אמת כח",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤂𐤁𐤅𐤓",
        "greek": "Θεός ἀληθινός δύναμις"
    },
    {
        "spanish": "Dios de redención",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, redención",
        "hebrew": "אלהים אמת",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤂𐤀𐤋",
        "greek": "Θεός ἀληθινός"
    },
    {
        "spanish": "Dios de sabiduría",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, sabiduría",
        "hebrew": "אלהים אמת חכמה",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܚܟܡܬܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤇𐤊𐤌𐤄",
        "greek": "Θεός ἀληθινός Σοφία"
    },
    {
        "spanish": "Dios de salvación",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, salvación",
        "hebrew": "אלהים אמת",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤉𐤔𐤏",
        "greek": "Θεός ἀληθινός"
    },
    {
        "spanish": "Dios de santidad",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, santidad",
        "hebrew": "אלהים אמת",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤒𐤃𐤔",
        "greek": "Θεός ἀληθινός"
    },
    {
        "spanish": "Dios de vida",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, vida",
        "hebrew": "אלהים אמת חיים",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ ܚܝܐ",
        "phoenician": "𐤀𐤋𐤄𐤉 𐤇𐤉",
        "greek": "Θεός ἀληθινός ζωή"
    },
    {
        "spanish": "Dios del cielo",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, cielo",
        "hebrew": "אלהים שמים",
        "aramaic": "ܐܠܗܐ ܫܡܝܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤔𐤌𐤉𐤌",
        "greek": "Θεός οὐρανός"
    },
    {
        "spanish": "Dios del mar",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, mar",
        "hebrew": "אלהים ים",
        "aramaic": "ܐܠܗܐ ܝܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤌",
        "greek": "Θεός θάλασσα"
    },
    {
        "spanish": "Dios exaltado",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, exaltado",
        "hebrew": "אלהים",
        "aramaic": "ܐܠܗܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤅𐤌",
        "greek": "Θεός"
    },
    {
        "spanish": "Dios fiel",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, fiel",
        "hebrew": "אלהים נאמן",
        "aramaic": "ܐܠܗܐ ܢܡܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤀𐤌𐤍",
        "greek": "Θεός πιστός"
    },
    {
        "spanish": "Dios glorioso",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, glorioso",
        "hebrew": "אלהים מכובד",
        "aramaic": "ܐܠܗܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤊𐤁𐤅𐤃",
        "greek": "Θεός ἔνδοξος"
    },
    {
        "spanish": "Dios grande",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, grande",
        "hebrew": "אלהים גדול",
        "aramaic": "ܐܠܗܐ ܪܒܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤃𐤅𐤋",
        "greek": "Θεός μέγας"
    },
    {
        "spanish": "Dios justo",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, justo",
        "hebrew": "אלהים צדיק",
        "aramaic": "ܐܠܗܐ ܨܕܝܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒",
        "greek": "Θεός δίκαιος"
    },
    {
        "spanish": "Dios mi Justicia",
        "description": "Ser Supremo de rectitud",
        "meaning": "Divino, mi, Justicia",
        "hebrew": "אלהים חסד צדק",
        "aramaic": "ܐܠܗܐ ܪܚܡܐ ܨܕܩܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤑𐤃𐤒 𐤋𐤉",
        "greek": "Θεός ἐλεήμων δικαιοσύνη"
    },
    {
        "spanish": "Dios mi Pastor",
        "description": "Ser Supremo Cuidador",
        "meaning": "Divino, mi, Pastor",
        "hebrew": "אלהים חסד רעה",
        "aramaic": "ܐܠܗܐ ܪܚܡܐ ܪܥܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤏𐤄 𐤋𐤉",
        "greek": "Θεός ἐλεήμων Ποιμήν"
    },
    {
        "spanish": "Dios mi Redentor",
        "description": "Ser Supremo Rescatador",
        "meaning": "Divino, mi, Redentor",
        "hebrew": "אלהים חסד גואל",
        "aramaic": "ܐܠܗܐ ܪܚܡܐ ܓܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤀𐤋 𐤋𐤉",
        "greek": "Θεός ἐλεήμων Λυτρωτής"
    },
    {
        "spanish": "Dios mi Rey",
        "description": "Ser Supremo Soberano",
        "meaning": "Divino, mi, Gobernante",
        "hebrew": "אלהים חסד מלך",
        "aramaic": "ܐܠܗܐ ܪܚܡܐ ܡܠܟܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤌𐤋𐤊 𐤋𐤉",
        "greek": "Θεός ἐλεήμων Βασιλεύς"
    },
    {
        "spanish": "Dios mi Salvador",
        "description": "Ser Supremo Libertador",
        "meaning": "Divino, mi, Salvador",
        "hebrew": "אלהים חסד ישועה",
        "aramaic": "ܐܠܗܐ ܪܚܡܐ ܝܫܘܥܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤉𐤔𐤏 𐤋𐤉",
        "greek": "Θεός ἐλεήμων Σωτήρ"
    },
    {
        "spanish": "Dios mi Santo",
        "description": "Ser Supremo apartado para lo sagrado",
        "meaning": "Divino, mi, Santo",
        "hebrew": "אלהים חסד קדוש",
        "aramaic": "ܐܠܗܐ ܪܚܡܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔 𐤋𐤉",
        "greek": "Θεός ἐλεήμων Ἅγιος"
    },
    {
        "spanish": "Dios misericordioso",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, misericordioso",
        "hebrew": "אלהים חסד",
        "aramaic": "ܐܠܗܐ ܪܚܡܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤓𐤇𐤌",
        "greek": "Θεός ἐλεήμων"
    },
    {
        "spanish": "Dios poderoso",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, poderoso",
        "hebrew": "אלהים גיבור",
        "aramaic": "ܐܠܗܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤂𐤁𐤅𐤓",
        "greek": "Θεός κραταιός"
    },
    {
        "spanish": "Dios santo",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, santo",
        "hebrew": "אלהים קדוש",
        "aramaic": "ܐܠܗܐ ܩܕܝܫܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤒𐤃𐤔",
        "greek": "Θεός Ἅγιος"
    },
    {
        "spanish": "Dios verdadero",
        "description": "Ser Supremo Divino",
        "meaning": "Divino, verdadero",
        "hebrew": "אלהים אמת",
        "aramaic": "ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤌 𐤀𐤌𐤕",
        "greek": "Θεός ἀληθινός"
    },
    {
        "spanish": "Débora",
        "description": "Profetisa y juez de Israel",
        "meaning": "Abeja",
        "hebrew": "דבורה",
        "aramaic": "ܕܒܘܪܗ",
        "phoenician": "𐤃𐤁𐤅𐤓𐤄",
        "greek": "Δέββρα"
    },
    {
        "spanish": "Efraín",
        "description": "Hijo de José, progenitor de una tribu",
        "meaning": "Fructífero",
        "hebrew": "אפרים",
        "aramaic": "ܐܦܪܝܡ",
        "phoenician": "𐤀𐤐𐤓𐤉𐤌",
        "greek": "Εφραΐμ"
    },
    {
        "spanish": "Eliseo",
        "description": "Profeta, sucesor de Elías",
        "meaning": "El Eterno es salvación",
        "hebrew": "אלישע",
        "aramaic": "ܐܠܝܫܥ",
        "phoenician": "𐤀𐤋𐤉𐤔𐤏",
        "greek": "Ελισαίος"
    },
    {
        "spanish": "Elí",
        "description": "Sacerdote que cuidó al joven Samuel",
        "meaning": "Ascendencia, elevado",
        "hebrew": "עלי",
        "aramaic": "ܥܠܝ",
        "phoenician": "𐤀𐤋𐤉",
        "greek": "Ηλὶ"
    },
    {
        "spanish": "Elías",
        "description": "Profeta que fue llevado al cielo en carro de fuego",
        "meaning": "Mi Eterno es Yahvé",
        "hebrew": "אליהו",
        "aramaic": "ܐܠܝܐ",
        "phoenician": "𐤀𐤋𐤉𐤀",
        "greek": "Ηλίας"
    },
    {
        "spanish": "Esaú",
        "description": "Hijo mayor de Isaac, vendió su primogenitura",
        "meaning": "Velludo",
        "hebrew": "עשו",
        "aramaic": "ܥܫܘ",
        "phoenician": "𐤏𐤔𐤅",
        "greek": "Ησαῦ"
    },
    {
        "spanish": "Esdras",
        "description": "Personaje bíblico.",
        "meaning": "Esdras",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤏𐤆𐤓𐤀",
        "greek": ""
    },
    {
        "spanish": "Ester",
        "description": "Reina de Persia, salvó a su pueblo del exterminio",
        "meaning": "Estrella, mirra",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤀𐤎𐤕𐤓",
        "greek": ""
    },
    {
        "spanish": "Eva",
        "description": "Primera mujer, madre de todos los vivientes",
        "meaning": "Vida, viviente",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤇𐤅𐤄",
        "greek": ""
    },
    {
        "spanish": "Ezequiel",
        "description": "Profeta durante el exilio en Babilonia",
        "meaning": "Dios fortalece",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤉𐤇𐤆𐤒𐤀𐤋",
        "greek": ""
    },
    {
        "spanish": "Felipe",
        "description": "Apóstol de Jesús, evangelista",
        "meaning": "Amante de caballos",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤐𐤋𐤐𐤎",
        "greek": ""
    },
    {
        "spanish": "Gad",
        "description": "Personaje bíblico.",
        "meaning": "Gad",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤂𐤃",
        "greek": ""
    },
    {
        "spanish": "Gedeón",
        "description": "Juez que venció a los madianitas con 300 hombres",
        "meaning": "Talaador, hachador",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤂𐤃𐤏𐤍",
        "greek": ""
    },
    {
        "spanish": "Heber",
        "description": "Personaje bíblico.",
        "meaning": "Heber",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤏𐤁𐤓",
        "greek": ""
    },
    {
        "spanish": "Herodes",
        "description": "Personaje bíblico.",
        "meaning": "Herodes",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤄𐤓𐤅𐤃𐤎",
        "greek": ""
    },
    {
        "spanish": "Isaac",
        "description": "Hijo de Abraham y Sara, padre de Jacob y Esaú",
        "meaning": "Risa",
        "hebrew": "יצחק",
        "aramaic": "ܝܨܚܩ",
        "phoenician": "𐤉𐤑𐤇𐤒",
        "greek": "Ἰσαάκ"
    },
    {
        "spanish": "Isacar",
        "description": "Personaje bíblico.",
        "meaning": "Isacar",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤉𐤔𐤔𐤊𐤓",
        "greek": ""
    },
    {
        "spanish": "Isaías",
        "description": "Profeta mayor, anunció el nacimiento del Mesías",
        "meaning": "Salvación de Yahvé",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤉𐤔𐤏𐤉𐤄𐤅",
        "greek": ""
    },
    {
        "spanish": "Ismael",
        "description": "Personaje bíblico.",
        "meaning": "Ismael",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤉𐤔𐤌𐤏𐤀𐤋",
        "greek": ""
    },
    {
        "spanish": "Jacob",
        "description": "Patriarca, padre de las doce tribus",
        "meaning": "Suplantador",
        "hebrew": "יעקב",
        "aramaic": "ܝܥܩܘܒ",
        "phoenician": "𐤉𐤏𐤒𐤁",
        "greek": "Ἰακώβ"
    },
    {
        "spanish": "Jafet",
        "description": "Personaje bíblico.",
        "meaning": "Jafet",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤉𐤐𐤕",
        "greek": ""
    },
    {
        "spanish": "Jefté",
        "description": "Personaje bíblico.",
        "meaning": "Jefté",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤉𐤐𐤕𐤇",
        "greek": ""
    },
    {
        "spanish": "Jehová Altísimo eterno",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, eterno",
        "hebrew": "יהוה עליון עולם",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Ὑψίστος Αἰώνιος"
    },
    {
        "spanish": "Jehová Altísimo exaltado",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, exaltado",
        "hebrew": "יהוה עליון",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤓𐤅𐤌",
        "greek": "Κύριος Ὑψίστος"
    },
    {
        "spanish": "Jehová Altísimo fiel",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, fiel",
        "hebrew": "יהוה עליון נאמן",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤀𐤌𐤍",
        "greek": "Κύριος Ὑψίστος πιστός"
    },
    {
        "spanish": "Jehová Altísimo glorioso",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, glorioso",
        "hebrew": "יהוה עליון מכובד",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Ὑψίστος ἔνδοξος"
    },
    {
        "spanish": "Jehová Altísimo grande",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, grande",
        "hebrew": "יהוה עליון גדול",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Ὑψίστος μέγας"
    },
    {
        "spanish": "Jehová Altísimo justo",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, justo",
        "hebrew": "יהוה עליון צדיק",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤑𐤃𐤒",
        "greek": "Κύριος Ὑψίστος δίκαιος"
    },
    {
        "spanish": "Jehová Altísimo poderoso",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, poderoso",
        "hebrew": "יהוה עליון גיבור",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Ὑψίστος κραταιός"
    },
    {
        "spanish": "Jehová Altísimo santo",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, santo",
        "hebrew": "יהוה עליון קדוש",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤒𐤃𐤔",
        "greek": "Κύριος Ὑψίστος Ἅγιος"
    },
    {
        "spanish": "Jehová Altísimo verdadero",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, Altísimo, verdadero",
        "hebrew": "יהוה עליון אמת",
        "aramaic": "ܝܗܘܗ ܥܠܝܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤀𐤌𐤕",
        "greek": "Κύριος Ὑψίστος ἀληθινός"
    },
    {
        "spanish": "Jehová Creador",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador",
        "hebrew": "יהוה בורא",
        "aramaic": "ܝܗܘܗ ܒܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀",
        "greek": "Κύριος Κτίστης"
    },
    {
        "spanish": "Jehová Creador de Israel",
        "description": "Eterno Hacedor del pueblo elegido",
        "meaning": "Eterno, Creador, Pueblo",
        "hebrew": "יהוה בורא אמת ישראל",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος Κτίστης ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jehová Creador de la mujer",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, mujer",
        "hebrew": "יהוה בורא אמת אשה",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܪܪܐ ܐܢܬܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤀𐤔𐤄",
        "greek": "Κύριος Κτίστης ἀληθινός γυνή"
    },
    {
        "spanish": "Jehová Creador de la tierra",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, tierra",
        "hebrew": "יהוה בורא אמת ארץ",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܪܪܐ ܐܪܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤀𐤓𐤑",
        "greek": "Κύριος Κτίστης ἀληθινός γῆ"
    },
    {
        "spanish": "Jehová Creador de la vida",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, vida",
        "hebrew": "יהוה בורא אמת חיים",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܪܪܐ ܚܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤇𐤉",
        "greek": "Κύριος Κτίστης ἀληθινός ζωή"
    },
    {
        "spanish": "Jehová Creador de los cielos",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, cielos",
        "hebrew": "יהוה בורא אמת קנא שמים",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܪܪܐ ܩܢܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Κτίστης ἀληθινός ζηλωτής οὐρανοί"
    },
    {
        "spanish": "Jehová Creador de todo",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, todo",
        "hebrew": "יהוה בורא אמת",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤊𐤋",
        "greek": "Κύριος Κτίστης ἀληθινός"
    },
    {
        "spanish": "Jehová Creador del cielo",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, cielo",
        "hebrew": "יהוה בורא שמים",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Κτίστης οὐρανός"
    },
    {
        "spanish": "Jehová Creador del hombre",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, hombre",
        "hebrew": "יהוה בורא אדם",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܐܢܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤀𐤃𐤌",
        "greek": "Κύριος Κτίστης ἄνθρωπος"
    },
    {
        "spanish": "Jehová Creador del mundo",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, mundo",
        "hebrew": "יהוה בורא עולם",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Κτίστης κόσμος"
    },
    {
        "spanish": "Jehová Creador del universo",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, universo",
        "hebrew": "יהוה בורא",
        "aramaic": "ܝܗܘܗ ܒܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤊𐤋",
        "greek": "Κύριος Κτίστης"
    },
    {
        "spanish": "Jehová Creador eterno",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, eterno",
        "hebrew": "יהוה בורא עולם",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Κτίστης Αἰώνιος"
    },
    {
        "spanish": "Jehová Creador exaltado",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, exaltado",
        "hebrew": "יהוה בורא",
        "aramaic": "ܝܗܘܗ ܒܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤓𐤅𐤌",
        "greek": "Κύριος Κτίστης"
    },
    {
        "spanish": "Jehová Creador fiel",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, fiel",
        "hebrew": "יהוה בורא נאמן",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤀𐤌𐤍",
        "greek": "Κύριος Κτίστης πιστός"
    },
    {
        "spanish": "Jehová Creador glorioso",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, glorioso",
        "hebrew": "יהוה בורא מכובד",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Κτίστης ἔνδοξος"
    },
    {
        "spanish": "Jehová Creador grande",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, grande",
        "hebrew": "יהוה בורא גדול",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Κτίστης μέγας"
    },
    {
        "spanish": "Jehová Creador justo",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, justo",
        "hebrew": "יהוה בורא צדיק",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤑𐤃𐤒",
        "greek": "Κύριος Κτίστης δίκαιος"
    },
    {
        "spanish": "Jehová Creador poderoso",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, poderoso",
        "hebrew": "יהוה בורא גיבור",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Κτίστης κραταιός"
    },
    {
        "spanish": "Jehová Creador santo",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, santo",
        "hebrew": "יהוה בורא קדוש",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤒𐤃𐤔",
        "greek": "Κύριος Κτίστης Ἅγιος"
    },
    {
        "spanish": "Jehová Creador verdadero",
        "description": "Eterno Hacedor de todo",
        "meaning": "Eterno, Creador, verdadero",
        "hebrew": "יהוה בורא אמת",
        "aramaic": "ܝܗܘܗ ܒܪܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤀𐤌𐤕",
        "greek": "Κύριος Κτίστης ἀληθινός"
    },
    {
        "spanish": "Jehová Dios Altísimo eterno",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון עולם",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Θεός Ὑψίστος Αἰώνιος"
    },
    {
        "spanish": "Jehová Dios Altísimo exaltado",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤓𐤅𐤌",
        "greek": "Κύριος Θεός Ὑψίστος"
    },
    {
        "spanish": "Jehová Dios Altísimo fiel",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון נאמן",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤀𐤌𐤍",
        "greek": "Κύριος Θεός Ὑψίστος πιστός"
    },
    {
        "spanish": "Jehová Dios Altísimo glorioso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון מכובד",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Θεός Ὑψίστος ἔνδοξος"
    },
    {
        "spanish": "Jehová Dios Altísimo grande",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון גדול",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Θεός Ὑψίστος μέγας"
    },
    {
        "spanish": "Jehová Dios Altísimo justo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון צדיק",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤑𐤃𐤒",
        "greek": "Κύριος Θεός Ὑψίστος δίκαιος"
    },
    {
        "spanish": "Jehová Dios Altísimo poderoso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון גיבור",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Θεός Ὑψίστος κραταιός"
    },
    {
        "spanish": "Jehová Dios Altísimo santo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון קדוש",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤒𐤃𐤔",
        "greek": "Κύριος Θεός Ὑψίστος Ἅγιος"
    },
    {
        "spanish": "Jehová Dios Altísimo verdadero",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Altísimo",
        "hebrew": "יהוה אלהים עליון אמת",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܥܠܝܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤏𐤋𐤉𐤅𐤍 𐤀𐤌𐤕",
        "greek": "Κύριος Θεός Ὑψίστος ἀληθινός"
    },
    {
        "spanish": "Jehová Dios de Abraham",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Abraham",
        "hebrew": "יהוה אלהים אמת אברהם",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܐܒܪܗܡ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤀𐤁𐤓𐤄𐤌",
        "greek": "Κύριος Θεός ἀληθινός Ἀβραάμ"
    },
    {
        "spanish": "Jehová Dios de Isaac",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Isaac",
        "hebrew": "יהוה אלהים אמת יצחק",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܝܨܚܩ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤉𐤑𐤇𐤒",
        "greek": "Κύριος Θεός ἀληθινός Ἰσαάκ"
    },
    {
        "spanish": "Jehová Dios de Jacob",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, Jacob",
        "hebrew": "יהוה אלהים אמת יעקב",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܝܥܩܘܒ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤉𐤏𐤒𐤁",
        "greek": "Κύριος Θεός ἀληθινός Ἰακώβ"
    },
    {
        "spanish": "Jehová Dios de esperanza",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, esperanza",
        "hebrew": "יהוה אלהים אמת תקוה",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܬܝܒܘܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤕𐤒𐤅𐤄",
        "greek": "Κύριος Θεός ἀληθινός ἐλπίς"
    },
    {
        "spanish": "Jehová Dios de fortaleza",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, fortaleza",
        "hebrew": "יהוה אלהים אמת עוז",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܥܘܙܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤆",
        "greek": "Κύριος Θεός ἀληθινός ὀχύρωμα"
    },
    {
        "spanish": "Jehová Dios de la tierra",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, tierra",
        "hebrew": "יהוה אלהים אמת ארץ",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܐܪܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤀𐤓𐤑",
        "greek": "Κύριος Θεός ἀληθινός γῆ"
    },
    {
        "spanish": "Jehová Dios de los cielos",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, cielos",
        "hebrew": "יהוה אלהים אמת קנא שמים",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής οὐρανοί"
    },
    {
        "spanish": "Jehová Dios de los ejércitos",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα"
    },
    {
        "spanish": "Jehová Dios de los ejércitos eterno",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות עולם",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα Αἰώνιος"
    },
    {
        "spanish": "Jehová Dios de los ejércitos exaltado",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤓𐤅𐤌",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα"
    },
    {
        "spanish": "Jehová Dios de los ejércitos fiel",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות נאמן",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤀𐤌𐤍",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα πιστός"
    },
    {
        "spanish": "Jehová Dios de los ejércitos glorioso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות מכובד",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα ἔνδοξος"
    },
    {
        "spanish": "Jehová Dios de los ejércitos grande",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות גדול",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα μέγας"
    },
    {
        "spanish": "Jehová Dios de los ejércitos justo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות צדיק",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤑𐤃𐤒",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα δίκαιος"
    },
    {
        "spanish": "Jehová Dios de los ejércitos poderoso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות גיבור",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα κραταιός"
    },
    {
        "spanish": "Jehová Dios de los ejércitos santo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות קדוש",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤒𐤃𐤔",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα Ἅγιος"
    },
    {
        "spanish": "Jehová Dios de los ejércitos verdadero",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, ejércitos",
        "hebrew": "יהוה אלהים אמת קנא צבאות אמת",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤑𐤁𐤀𐤅𐤕 𐤀𐤌𐤕",
        "greek": "Κύριος Θεός ἀληθινός ζηλωτής στρατεύματα ἀληθινός"
    },
    {
        "spanish": "Jehová Dios de luz",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, luz",
        "hebrew": "יהוה אלהים אמת אור",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܢܗܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤅𐤓",
        "greek": "Κύριος Θεός ἀληθινός φῶς"
    },
    {
        "spanish": "Jehová Dios de redención",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, redención",
        "hebrew": "יהוה אלהים אמת",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋",
        "greek": "Κύριος Θεός ἀληθινός"
    },
    {
        "spanish": "Jehová Dios de refugio",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, refugio",
        "hebrew": "יהוה אלהים אמת מחסה",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܡܚܨܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤇𐤎𐤄",
        "greek": "Κύριος Θεός ἀληθινός καταφύγιον"
    },
    {
        "spanish": "Jehová Dios de sabiduría",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, sabiduría",
        "hebrew": "יהוה אלהים אמת חכמה",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܚܟܡܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤇𐤊𐤌𐤄",
        "greek": "Κύριος Θεός ἀληθινός Σοφία"
    },
    {
        "spanish": "Jehová Dios de salvación",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, salvación",
        "hebrew": "יהוה אלהים אמת",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏",
        "greek": "Κύριος Θεός ἀληθινός"
    },
    {
        "spanish": "Jehová Dios de verdad",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, verdad",
        "hebrew": "יהוה אלהים אמת אמת",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤌𐤕",
        "greek": "Κύριος Θεός ἀληθινός ἀλήθεια"
    },
    {
        "spanish": "Jehová Dios de vida",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, vida",
        "hebrew": "יהוה אלהים אמת חיים",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܪܪܐ ܚܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤇𐤉",
        "greek": "Κύριος Θεός ἀληθινός ζωή"
    },
    {
        "spanish": "Jehová Dios del cielo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, cielo",
        "hebrew": "יהוה אלהים שמים",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Θεός οὐρανός"
    },
    {
        "spanish": "Jehová Dios del mar",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Divino, mar",
        "hebrew": "יהוה אלהים ים",
        "aramaic": "ܝܗܘܗ ܐܠܗܐ ܝܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤋𐤄𐤉𐤌 𐤉𐤌",
        "greek": "Κύριος Θεός θάλασσα"
    },
    {
        "spanish": "Jehová Justicia",
        "description": "Eterno Rectitud.",
        "meaning": "Eterno, Justicia",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia de Israel",
        "description": "Eterno Rectitud Pueblo de Dios.",
        "meaning": "Eterno, Justicia, Pueblo",
        "hebrew": "יהוה צדק אמת ישראל",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος δικαιοσύνη ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jehová Justicia de su pueblo",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, su",
        "hebrew": "יהוה צדק אמת עם",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܫܪܪܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤏𐤌𐤅",
        "greek": "Κύριος δικαιοσύνη ἀληθινός λαός"
    },
    {
        "spanish": "Jehová Justicia del alma",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, alma",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤍𐤐𐤔",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia del corazón",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, corazón",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤋𐤁",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia del espíritu",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, espíritu",
        "hebrew": "יהוה צדק רוח",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܪܘܚܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤓𐤅𐤇",
        "greek": "Κύριος δικαιοσύνη Πνεῦμα"
    },
    {
        "spanish": "Jehová Justicia del fiel",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, fiel",
        "hebrew": "יהוה צדק נאמן",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤀𐤌𐤍",
        "greek": "Κύριος δικαιοσύνη πιστός"
    },
    {
        "spanish": "Jehová Justicia del humilde",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, humilde",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤏𐤍𐤅",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia del justo",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, justo",
        "hebrew": "יהוה צדק צדיק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤑𐤃𐤒",
        "greek": "Κύριος δικαιοσύνη δίκαιος"
    },
    {
        "spanish": "Jehová Justicia del pobre",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, pobre",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤏𐤍𐤉",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia del pueblo",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, pueblo",
        "hebrew": "יהוה צדק עם",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤏𐤌",
        "greek": "Κύριος δικαιοσύνη λαός"
    },
    {
        "spanish": "Jehová Justicia eterna",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, eterna",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia fiel",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, fiel",
        "hebrew": "יהוה צדק נאמן",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤀𐤌𐤍",
        "greek": "Κύριος δικαιοσύνη πιστός"
    },
    {
        "spanish": "Jehová Justicia gloriosa",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, gloriosa",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia grande",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, grande",
        "hebrew": "יהוה צדק גדול",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος δικαιοσύνη μέγας"
    },
    {
        "spanish": "Jehová Justicia perfecta",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, perfecta",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤕𐤌",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia poderosa",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, poderosa",
        "hebrew": "יהוה צדק כח",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος δικαιοσύνη δύναμις"
    },
    {
        "spanish": "Jehová Justicia santa",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, santa",
        "hebrew": "יהוה צדק",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤒𐤃𐤔",
        "greek": "Κύριος δικαιοσύνη"
    },
    {
        "spanish": "Jehová Justicia verdadera",
        "description": "Eterno Rectitud Personaje bíblico.",
        "meaning": "Eterno, Justicia, verdadera",
        "hebrew": "יהוה צדק אמת",
        "aramaic": "ܝܗܘܗ ܨܕܩܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤀𐤌𐤕",
        "greek": "Κύριος δικαιοσύνη ἀλήθεια"
    },
    {
        "spanish": "Jehová Pastor de Israel",
        "description": "Eterno Cuidador Pueblo de Dios.",
        "meaning": "Eterno, Pastor, Pueblo",
        "hebrew": "יהוה רעה אמת ישראל",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος Ποιμήν ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jehová Pastor de justicia",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, justicia",
        "hebrew": "יהוה רעה אמת צדק",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܪܪܐ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤑𐤃𐤒",
        "greek": "Κύριος Ποιμήν ἀληθινός δικαιοσύνη"
    },
    {
        "spanish": "Jehová Pastor de los fieles",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, fieles",
        "hebrew": "יהוה רעה אמת קנא נאמנים",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܪܪܐ ܩܢܐ ܢܡܢܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤀𐤌𐤍",
        "greek": "Κύριος Ποιμήν ἀληθινός ζηλωτής πιστοί"
    },
    {
        "spanish": "Jehová Pastor de paz",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, paz",
        "hebrew": "יהוה רעה אמת שלום",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܪܪܐ ܫܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤔𐤋𐤌",
        "greek": "Κύριος Ποιμήν ἀληθινός εἰρήνη"
    },
    {
        "spanish": "Jehová Pastor de su pueblo",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, su",
        "hebrew": "יהוה רעה אמת עם",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܪܪܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤏𐤌𐤅",
        "greek": "Κύριος Ποιμήν ἀληθινός λαός"
    },
    {
        "spanish": "Jehová Pastor de verdad",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, verdad",
        "hebrew": "יהוה רעה אמת אמת",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܪܪܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤀𐤌𐤕",
        "greek": "Κύριος Ποιμήν ἀληθινός ἀλήθεια"
    },
    {
        "spanish": "Jehová Pastor de vida",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, vida",
        "hebrew": "יהוה רעה אמת חיים",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܪܪܐ ܚܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤇𐤉",
        "greek": "Κύριος Ποιμήν ἀληθινός ζωή"
    },
    {
        "spanish": "Jehová Pastor del camino",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, camino",
        "hebrew": "יהוה רעה דרך",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܐܘܪܚܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤃𐤓𐤊",
        "greek": "Κύριος Ποιμήν Ὁδός"
    },
    {
        "spanish": "Jehová Pastor del pueblo",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, pueblo",
        "hebrew": "יהוה רעה עם",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤏𐤌",
        "greek": "Κύριος Ποιμήν λαός"
    },
    {
        "spanish": "Jehová Pastor del rebaño",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, rebaño",
        "hebrew": "יהוה רעה",
        "aramaic": "ܝܗܘܗ ܪܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤐𐤓",
        "greek": "Κύριος Ποιμήν"
    },
    {
        "spanish": "Jehová Pastor eterno",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, eterno",
        "hebrew": "יהוה רעה עולם",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Ποιμήν Αἰώνιος"
    },
    {
        "spanish": "Jehová Pastor fiel",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, fiel",
        "hebrew": "יהוה רעה נאמן",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤀𐤌𐤍",
        "greek": "Κύριος Ποιμήν πιστός"
    },
    {
        "spanish": "Jehová Pastor glorioso",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, glorioso",
        "hebrew": "יהוה רעה מכובד",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Ποιμήν ἔνδοξος"
    },
    {
        "spanish": "Jehová Pastor grande",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, grande",
        "hebrew": "יהוה רעה גדול",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Ποιμήν μέγας"
    },
    {
        "spanish": "Jehová Pastor justo",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, justo",
        "hebrew": "יהוה רעה צדיק",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤑𐤃𐤒",
        "greek": "Κύριος Ποιμήν δίκαιος"
    },
    {
        "spanish": "Jehová Pastor poderoso",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, poderoso",
        "hebrew": "יהוה רעה גיבור",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Ποιμήν κραταιός"
    },
    {
        "spanish": "Jehová Pastor santo",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, santo",
        "hebrew": "יהוה רעה קדוש",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤒𐤃𐤔",
        "greek": "Κύριος Ποιμήν Ἅγιος"
    },
    {
        "spanish": "Jehová Pastor verdadero",
        "description": "Eterno Cuidador Personaje bíblico.",
        "meaning": "Eterno, Pastor, verdadero",
        "hebrew": "יהוה רעה אמת",
        "aramaic": "ܝܗܘܗ ܪܥܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤀𐤌𐤕",
        "greek": "Κύριος Ποιμήν ἀληθινός"
    },
    {
        "spanish": "Jehová Redentor de Israel",
        "description": "Eterno Rescatador Pueblo de Dios.",
        "meaning": "Eterno, Redentor, Pueblo",
        "hebrew": "יהוה גואל אמת ישראל",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος Λυτρωτής ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jehová Redentor de su pueblo",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, su",
        "hebrew": "יהוה גואל אמת עם",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܫܪܪܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤏𐤌𐤅",
        "greek": "Κύριος Λυτρωτής ἀληθινός λαός"
    },
    {
        "spanish": "Jehová Redentor de vida",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, vida",
        "hebrew": "יהוה גואל אמת חיים",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܫܪܪܐ ܚܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤇𐤉",
        "greek": "Κύριος Λυτρωτής ἀληθινός ζωή"
    },
    {
        "spanish": "Jehová Redentor del alma",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, alma",
        "hebrew": "יהוה גואל",
        "aramaic": "ܝܗܘܗ ܓܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤍𐤐𐤔",
        "greek": "Κύριος Λυτρωτής"
    },
    {
        "spanish": "Jehová Redentor del corazón",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, corazón",
        "hebrew": "יהוה גואל",
        "aramaic": "ܝܗܘܗ ܓܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤋𐤁",
        "greek": "Κύριος Λυτρωτής"
    },
    {
        "spanish": "Jehová Redentor del fiel",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, fiel",
        "hebrew": "יהוה גואל נאמן",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤀𐤌𐤍",
        "greek": "Κύριος Λυτρωτής πιστός"
    },
    {
        "spanish": "Jehová Redentor del humilde",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, humilde",
        "hebrew": "יהוה גואל",
        "aramaic": "ܝܗܘܗ ܓܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤏𐤍𐤅",
        "greek": "Κύριος Λυτρωτής"
    },
    {
        "spanish": "Jehová Redentor del justo",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, justo",
        "hebrew": "יהוה גואל צדיק",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤑𐤃𐤒",
        "greek": "Κύριος Λυτρωτής δίκαιος"
    },
    {
        "spanish": "Jehová Redentor del pobre",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, pobre",
        "hebrew": "יהוה גואל",
        "aramaic": "ܝܗܘܗ ܓܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤏𐤍𐤉",
        "greek": "Κύριος Λυτρωτής"
    },
    {
        "spanish": "Jehová Redentor del pueblo",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, pueblo",
        "hebrew": "יהוה גואל עם",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤏𐤌",
        "greek": "Κύριος Λυτρωτής λαός"
    },
    {
        "spanish": "Jehová Redentor eterno",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, eterno",
        "hebrew": "יהוה גואל עולם",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Λυτρωτής Αἰώνιος"
    },
    {
        "spanish": "Jehová Redentor fiel",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, fiel",
        "hebrew": "יהוה גואל נאמן",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤀𐤌𐤍",
        "greek": "Κύριος Λυτρωτής πιστός"
    },
    {
        "spanish": "Jehová Redentor glorioso",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, glorioso",
        "hebrew": "יהוה גואל מכובד",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Λυτρωτής ἔνδοξος"
    },
    {
        "spanish": "Jehová Redentor grande",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, grande",
        "hebrew": "יהוה גואל גדול",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Λυτρωτής μέγας"
    },
    {
        "spanish": "Jehová Redentor justo",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, justo",
        "hebrew": "יהוה גואל צדיק",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤑𐤃𐤒",
        "greek": "Κύριος Λυτρωτής δίκαιος"
    },
    {
        "spanish": "Jehová Redentor poderoso",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, poderoso",
        "hebrew": "יהוה גואל גיבור",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Λυτρωτής κραταιός"
    },
    {
        "spanish": "Jehová Redentor santo",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, santo",
        "hebrew": "יהוה גואל קדוש",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤒𐤃𐤔",
        "greek": "Κύριος Λυτρωτής Ἅγιος"
    },
    {
        "spanish": "Jehová Redentor verdadero",
        "description": "Eterno Rescatador Personaje bíblico.",
        "meaning": "Eterno, Redentor, verdadero",
        "hebrew": "יהוה גואל אמת",
        "aramaic": "ܝܗܘܗ ܓܠܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤀𐤌𐤕",
        "greek": "Κύριος Λυτρωτής ἀληθινός"
    },
    {
        "spanish": "Jehová Rey de Israel",
        "description": "Eterno Soberano Pueblo de Dios.",
        "meaning": "Eterno, Gobernante, Pueblo",
        "hebrew": "יהוה מלך אמת ישראל",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος Βασιλεύς ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jehová Rey de su pueblo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, su",
        "hebrew": "יהוה מלך אמת עם",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܫܪܪܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤏𐤌𐤅",
        "greek": "Κύριος Βασιλεύς ἀληθινός λαός"
    },
    {
        "spanish": "Jehová Rey de toda la tierra",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, toda",
        "hebrew": "יהוה מלך אמת ארץ",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܫܪܪܐ ܐܪܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤊𐤋 𐤀𐤓𐤑",
        "greek": "Κύριος Βασιλεύς ἀληθινός γῆ"
    },
    {
        "spanish": "Jehová Rey del cielo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, cielo",
        "hebrew": "יהוה מלך שמים",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Βασιλεύς οὐρανός"
    },
    {
        "spanish": "Jehová Rey del mundo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, mundo",
        "hebrew": "יהוה מלך עולם",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Βασιλεύς κόσμος"
    },
    {
        "spanish": "Jehová Rey del pueblo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, pueblo",
        "hebrew": "יהוה מלך עם",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤏𐤌",
        "greek": "Κύριος Βασιλεύς λαός"
    },
    {
        "spanish": "Jehová Rey eterno",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, eterno",
        "hebrew": "יהוה מלך עולם",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Βασιλεύς Αἰώνιος"
    },
    {
        "spanish": "Jehová Rey eterno del cielo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, eterno",
        "hebrew": "יהוה מלך עולם שמים",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܥܠܡܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤏𐤅𐤋𐤌 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Βασιλεύς Αἰώνιος οὐρανός"
    },
    {
        "spanish": "Jehová Rey fiel",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, fiel",
        "hebrew": "יהוה מלך נאמן",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤀𐤌𐤍",
        "greek": "Κύριος Βασιλεύς πιστός"
    },
    {
        "spanish": "Jehová Rey glorioso",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, glorioso",
        "hebrew": "יהוה מלך מכובד",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Βασιλεύς ἔνδοξος"
    },
    {
        "spanish": "Jehová Rey glorioso del cielo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, glorioso",
        "hebrew": "יהוה מלך מכובד שמים",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܫܘܒܚܢܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤊𐤁𐤅𐤃 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Βασιλεύς ἔνδοξος οὐρανός"
    },
    {
        "spanish": "Jehová Rey grande",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, grande",
        "hebrew": "יהוה מלך גדול",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Βασιλεύς μέγας"
    },
    {
        "spanish": "Jehová Rey justo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, justo",
        "hebrew": "יהוה מלך צדיק",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤑𐤃𐤒",
        "greek": "Κύριος Βασιλεύς δίκαιος"
    },
    {
        "spanish": "Jehová Rey justo del cielo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, justo",
        "hebrew": "יהוה מלך צדיק שמים",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܨܕܝܩܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤑𐤃𐤒 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Βασιλεύς δίκαιος οὐρανός"
    },
    {
        "spanish": "Jehová Rey poderoso",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, poderoso",
        "hebrew": "יהוה מלך גיבור",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Βασιλεύς κραταιός"
    },
    {
        "spanish": "Jehová Rey poderoso del cielo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, poderoso",
        "hebrew": "יהוה מלך גיבור שמים",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܚܝܠܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤂𐤁𐤅𐤓 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος Βασιλεύς κραταιός οὐρανός"
    },
    {
        "spanish": "Jehová Rey santo",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, santo",
        "hebrew": "יהוה מלך קדוש",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤒𐤃𐤔",
        "greek": "Κύριος Βασιλεύς Ἅγιος"
    },
    {
        "spanish": "Jehová Rey verdadero",
        "description": "Eterno Soberano Personaje bíblico.",
        "meaning": "Eterno, Gobernante, verdadero",
        "hebrew": "יהוה מלך אמת",
        "aramaic": "ܝܗܘܗ ܡܠܟܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤀𐤌𐤕",
        "greek": "Κύριος Βασιλεύς ἀληθινός"
    },
    {
        "spanish": "Jehová Salvador de Israel",
        "description": "Eterno Libertador Pueblo de Dios.",
        "meaning": "Eterno, Salvador, Pueblo",
        "hebrew": "יהוה ישועה אמת ישראל",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος Σωτήρ ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jehová Salvador de su pueblo",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, su",
        "hebrew": "יהוה ישועה אמת עם",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܫܪܪܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤏𐤌𐤅",
        "greek": "Κύριος Σωτήρ ἀληθινός λαός"
    },
    {
        "spanish": "Jehová Salvador de vida",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, vida",
        "hebrew": "יהוה ישועה אמת חיים",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܫܪܪܐ ܚܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤇𐤉",
        "greek": "Κύριος Σωτήρ ἀληθινός ζωή"
    },
    {
        "spanish": "Jehová Salvador del corazón",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, corazón",
        "hebrew": "יהוה ישועה",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤋𐤁",
        "greek": "Κύριος Σωτήρ"
    },
    {
        "spanish": "Jehová Salvador del fiel",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, fiel",
        "hebrew": "יהוה ישועה נאמן",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤀𐤌𐤍",
        "greek": "Κύριος Σωτήρ πιστός"
    },
    {
        "spanish": "Jehová Salvador del humilde",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, humilde",
        "hebrew": "יהוה ישועה",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤏𐤍𐤅",
        "greek": "Κύριος Σωτήρ"
    },
    {
        "spanish": "Jehová Salvador del justo",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, justo",
        "hebrew": "יהוה ישועה צדיק",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤑𐤃𐤒",
        "greek": "Κύριος Σωτήρ δίκαιος"
    },
    {
        "spanish": "Jehová Salvador del justo fiel",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, justo",
        "hebrew": "יהוה ישועה צדיק נאמן",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܨܕܝܩܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤑𐤃𐤒 𐤀𐤌𐤍",
        "greek": "Κύριος Σωτήρ δίκαιος πιστός"
    },
    {
        "spanish": "Jehová Salvador del pobre",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, pobre",
        "hebrew": "יהוה ישועה",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤏𐤍𐤉",
        "greek": "Κύριος Σωτήρ"
    },
    {
        "spanish": "Jehová Salvador del pueblo",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, pueblo",
        "hebrew": "יהוה ישועה עם",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤏𐤌",
        "greek": "Κύριος Σωτήρ λαός"
    },
    {
        "spanish": "Jehová Salvador eterno",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, eterno",
        "hebrew": "יהוה ישועה עולם",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Σωτήρ Αἰώνιος"
    },
    {
        "spanish": "Jehová Salvador fiel",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, fiel",
        "hebrew": "יהוה ישועה נאמן",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤀𐤌𐤍",
        "greek": "Κύριος Σωτήρ πιστός"
    },
    {
        "spanish": "Jehová Salvador glorioso",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, glorioso",
        "hebrew": "יהוה ישועה מכובד",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Σωτήρ ἔνδοξος"
    },
    {
        "spanish": "Jehová Salvador grande",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, grande",
        "hebrew": "יהוה ישועה גדול",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Σωτήρ μέγας"
    },
    {
        "spanish": "Jehová Salvador justo",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, justo",
        "hebrew": "יהוה ישועה צדיק",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤑𐤃𐤒",
        "greek": "Κύριος Σωτήρ δίκαιος"
    },
    {
        "spanish": "Jehová Salvador poderoso",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, poderoso",
        "hebrew": "יהוה ישועה גיבור",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Σωτήρ κραταιός"
    },
    {
        "spanish": "Jehová Salvador santo",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, santo",
        "hebrew": "יהוה ישועה קדוש",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤒𐤃𐤔",
        "greek": "Κύριος Σωτήρ Ἅγιος"
    },
    {
        "spanish": "Jehová Salvador verdadero",
        "description": "Eterno Libertador Personaje bíblico.",
        "meaning": "Eterno, Salvador, verdadero",
        "hebrew": "יהוה ישועה אמת",
        "aramaic": "ܝܗܘܗ ܝܫܘܥܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤀𐤌𐤕",
        "greek": "Κύριος Σωτήρ ἀληθινός"
    },
    {
        "spanish": "Jehová Santo",
        "description": "Eterno Apartado para Dios.",
        "meaning": "Eterno, Santo",
        "hebrew": "יהוה קדוש",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔",
        "greek": "Κύριος Ἅγιος"
    },
    {
        "spanish": "Jehová Santo de Israel",
        "description": "Eterno Apartado para Dios Pueblo de Dios.",
        "meaning": "Eterno, Santo, Pueblo",
        "hebrew": "יהוה קדוש אמת ישראל",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος Ἅγιος ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jehová Santo de su pueblo",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, su",
        "hebrew": "יהוה קדוש אמת עם",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܫܪܪܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤏𐤌𐤅",
        "greek": "Κύριος Ἅγιος ἀληθινός λαός"
    },
    {
        "spanish": "Jehová Santo del alma",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, alma",
        "hebrew": "יהוה קדוש",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤍𐤐𐤔",
        "greek": "Κύριος Ἅγιος"
    },
    {
        "spanish": "Jehová Santo del corazón",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, corazón",
        "hebrew": "יהוה קדוש",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤋𐤁",
        "greek": "Κύριος Ἅγιος"
    },
    {
        "spanish": "Jehová Santo del espíritu",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, espíritu",
        "hebrew": "יהוה קדוש רוח",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܪܘܚܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤓𐤅𐤇",
        "greek": "Κύριος Ἅγιος Πνεῦμα"
    },
    {
        "spanish": "Jehová Santo del fiel",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, fiel",
        "hebrew": "יהוה קדוש נאמן",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤀𐤌𐤍",
        "greek": "Κύριος Ἅγιος πιστός"
    },
    {
        "spanish": "Jehová Santo del humilde",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, humilde",
        "hebrew": "יהוה קדוש",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤏𐤍𐤅",
        "greek": "Κύριος Ἅγιος"
    },
    {
        "spanish": "Jehová Santo del justo",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, justo",
        "hebrew": "יהוה קדוש צדיק",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤑𐤃𐤒",
        "greek": "Κύριος Ἅγιος δίκαιος"
    },
    {
        "spanish": "Jehová Santo del pobre",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, pobre",
        "hebrew": "יהוה קדוש",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤏𐤍𐤉",
        "greek": "Κύριος Ἅγιος"
    },
    {
        "spanish": "Jehová Santo del pueblo",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, pueblo",
        "hebrew": "יהוה קדוש עם",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܥܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤏𐤌",
        "greek": "Κύριος Ἅγιος λαός"
    },
    {
        "spanish": "Jehová Santo eterno",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, eterno",
        "hebrew": "יהוה קדוש עולם",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Ἅγιος Αἰώνιος"
    },
    {
        "spanish": "Jehová Santo fiel",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, fiel",
        "hebrew": "יהוה קדוש נאמן",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤀𐤌𐤍",
        "greek": "Κύριος Ἅγιος πιστός"
    },
    {
        "spanish": "Jehová Santo glorioso",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, glorioso",
        "hebrew": "יהוה קדוש מכובד",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Ἅγιος ἔνδοξος"
    },
    {
        "spanish": "Jehová Santo grande",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, grande",
        "hebrew": "יהוה קדוש גדול",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος Ἅγιος μέγας"
    },
    {
        "spanish": "Jehová Santo justo",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, justo",
        "hebrew": "יהוה קדוש צדיק",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤑𐤃𐤒",
        "greek": "Κύριος Ἅγιος δίκαιος"
    },
    {
        "spanish": "Jehová Santo poderoso",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, poderoso",
        "hebrew": "יהוה קדוש גיבור",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Ἅγιος κραταιός"
    },
    {
        "spanish": "Jehová Santo temible",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, temible",
        "hebrew": "יהוה קדוש",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤉𐤓𐤀",
        "greek": "Κύριος Ἅγιος"
    },
    {
        "spanish": "Jehová Santo verdadero",
        "description": "Eterno Apartado para Dios Personaje bíblico.",
        "meaning": "Eterno, Santo, verdadero",
        "hebrew": "יהוה קדוש אמת",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤀𐤌𐤕",
        "greek": "Κύριος Ἅγιος ἀληθινός"
    },
    {
        "spanish": "Jehová de Abraham",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Abraham",
        "hebrew": "יהוה אמת אברהם",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܐܒܪܗܡ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤁𐤓𐤄𐤌",
        "greek": "Κύριος ἀληθινός Ἀβραάμ"
    },
    {
        "spanish": "Jehová de Isaac",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Isaac",
        "hebrew": "יהוה אמת יצחק",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܝܨܚܩ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤑𐤇𐤒",
        "greek": "Κύριος ἀληθινός Ἰσαάκ"
    },
    {
        "spanish": "Jehová de Israel",
        "description": "Eterno del pueblo elegido",
        "meaning": "Eterno, Pueblo",
        "hebrew": "יהוה אמת ישראל",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Κύριος ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jehová de Jacob",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Jacob",
        "hebrew": "יהוה אמת יעקב",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܝܥܩܘܒ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤏𐤒𐤁",
        "greek": "Κύριος ἀληθινός Ἰακώβ"
    },
    {
        "spanish": "Jehová de Jerusalén",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Jerusalén",
        "hebrew": "יהוה אמת",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤓𐤅𐤔𐤋𐤌",
        "greek": "Κύριος ἀληθινός"
    },
    {
        "spanish": "Jehová de Judá",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, Judá",
        "hebrew": "יהוה אמת",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤄𐤅𐤃𐤄",
        "greek": "Κύριος ἀληθινός"
    },
    {
        "spanish": "Jehová de la tierra",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, tierra",
        "hebrew": "יהוה אמת ארץ",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܐܪܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤓𐤑",
        "greek": "Κύριος ἀληθινός γῆ"
    },
    {
        "spanish": "Jehová de los cielos",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, cielos",
        "hebrew": "יהוה אמת קנא שמים",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος ἀληθινός ζηλωτής οὐρανοί"
    },
    {
        "spanish": "Jehová de los ejércitos",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, ejércitos",
        "hebrew": "יהוה אמת קנא צבאות",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα"
    },
    {
        "spanish": "Jehová de los ejércitos eterno",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, eterno",
        "hebrew": "יהוה אמת קנא צבאות עולם",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα Αἰώνιος"
    },
    {
        "spanish": "Jehová de los ejércitos exaltado",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, exaltado",
        "hebrew": "יהוה אמת קנא צבאות",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤓𐤅𐤌",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα"
    },
    {
        "spanish": "Jehová de los ejércitos fiel",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, fiel",
        "hebrew": "יהוה אמת קנא צבאות נאמן",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤀𐤌𐤍",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα πιστός"
    },
    {
        "spanish": "Jehová de los ejércitos glorioso",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, glorioso",
        "hebrew": "יהוה אמת קנא צבאות מכובד",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα ἔνδοξος"
    },
    {
        "spanish": "Jehová de los ejércitos grande",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, grande",
        "hebrew": "יהוה אמת קנא צבאות גדול",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα μέγας"
    },
    {
        "spanish": "Jehová de los ejércitos justo",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, justo",
        "hebrew": "יהוה אמת קנא צבאות צדיק",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤑𐤃𐤒",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα δίκαιος"
    },
    {
        "spanish": "Jehová de los ejércitos poderoso",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, poderoso",
        "hebrew": "יהוה אמת קנא צבאות גיבור",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα κραταιός"
    },
    {
        "spanish": "Jehová de los ejércitos santo",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, santo",
        "hebrew": "יהוה אמת קנא צבאות קדוש",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤒𐤃𐤔",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα Ἅγιος"
    },
    {
        "spanish": "Jehová de los ejércitos verdadero",
        "description": "Ser Supremo Altísimo verdadero",
        "meaning": "Eterno, ejércitos, verdadero",
        "hebrew": "יהוה אמת קנא צבאות אמת",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤀𐤌𐤕",
        "greek": "Κύριος ἀληθινός ζηλωτής στρατεύματα ἀληθινός"
    },
    {
        "spanish": "Jehová del cielo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, cielo",
        "hebrew": "יהוה שמים",
        "aramaic": "ܝܗܘܗ ܫܡܝܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤔𐤌𐤉𐤌",
        "greek": "Κύριος οὐρανός"
    },
    {
        "spanish": "Jehová del mar",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, mar",
        "hebrew": "יהוה ים",
        "aramaic": "ܝܗܘܗ ܝܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤌",
        "greek": "Κύριος θάλασσα"
    },
    {
        "spanish": "Jehová eterno",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, eterno",
        "hebrew": "יהוה עולם",
        "aramaic": "ܝܗܘܗ ܥܠܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Αἰώνιος"
    },
    {
        "spanish": "Jehová exaltado",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, exaltado",
        "hebrew": "יהוה",
        "aramaic": "ܝܗܘܗ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤅𐤌",
        "greek": "Κύριος"
    },
    {
        "spanish": "Jehová fiel",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, fiel",
        "hebrew": "יהוה נאמן",
        "aramaic": "ܝܗܘܗ ܢܡܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤌𐤍",
        "greek": "Κύριος πιστός"
    },
    {
        "spanish": "Jehová glorioso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, glorioso",
        "hebrew": "יהוה מכובד",
        "aramaic": "ܝܗܘܗ ܫܘܒܚܢܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος ἔνδοξος"
    },
    {
        "spanish": "Jehová grande",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, grande",
        "hebrew": "יהוה גדול",
        "aramaic": "ܝܗܘܗ ܪܒܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤃𐤅𐤋",
        "greek": "Κύριος μέγας"
    },
    {
        "spanish": "Jehová justo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, justo",
        "hebrew": "יהוה צדיק",
        "aramaic": "ܝܗܘܗ ܨܕܝܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒",
        "greek": "Κύριος δίκαιος"
    },
    {
        "spanish": "Jehová mi Justicia",
        "description": "Eterno de perfecta rectitud",
        "meaning": "Eterno, mi, Justicia",
        "hebrew": "יהוה חסד צדק",
        "aramaic": "ܝܗܘܗ ܪܚܡܐ ܨܕܩܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤋𐤉",
        "greek": "Κύριος ἐλεήμων δικαιοσύνη"
    },
    {
        "spanish": "Jehová mi Pastor",
        "description": "Eterno Cuidador fiel",
        "meaning": "Eterno, mi, Pastor",
        "hebrew": "יהוה חסד רעה",
        "aramaic": "ܝܗܘܗ ܪܚܡܐ ܪܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤋𐤉",
        "greek": "Κύριος ἐλεήμων Ποιμήν"
    },
    {
        "spanish": "Jehová mi Redentor",
        "description": "Eterno Rescatador fiel",
        "meaning": "Eterno, mi, Redentor",
        "hebrew": "יהוה חסד גואל",
        "aramaic": "ܝܗܘܗ ܪܚܡܐ ܓܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤋𐤉",
        "greek": "Κύριος ἐλεήμων Λυτρωτής"
    },
    {
        "spanish": "Jehová mi Rey",
        "description": "Eterno Soberano fiel",
        "meaning": "Eterno, mi, Gobernante",
        "hebrew": "יהוה חסד מלך",
        "aramaic": "ܝܗܘܗ ܪܚܡܐ ܡܠܟܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤋𐤉",
        "greek": "Κύριος ἐλεήμων Βασιλεύς"
    },
    {
        "spanish": "Jehová mi Salvador",
        "description": "Eterno Libertador fiel",
        "meaning": "Eterno, mi, Salvador",
        "hebrew": "יהוה חסד ישועה",
        "aramaic": "ܝܗܘܗ ܪܚܡܐ ܝܫܘܥܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤋𐤉",
        "greek": "Κύριος ἐλεήμων Σωτήρ"
    },
    {
        "spanish": "Jehová mi Santo",
        "description": "Eterno apartado para lo sagrado",
        "meaning": "Eterno, mi, Santo",
        "hebrew": "יהוה חסד קדוש",
        "aramaic": "ܝܗܘܗ ܪܚܡܐ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤋𐤉",
        "greek": "Κύριος ἐλεήμων Ἅγιος"
    },
    {
        "spanish": "Jehová misericordioso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, misericordioso",
        "hebrew": "יהוה חסד",
        "aramaic": "ܝܗܘܗ ܪܚܡܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤓𐤇𐤌",
        "greek": "Κύριος ἐλεήμων"
    },
    {
        "spanish": "Jehová poderoso",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, poderoso",
        "hebrew": "יהוה גיבור",
        "aramaic": "ܝܗܘܗ ܚܝܠܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος κραταιός"
    },
    {
        "spanish": "Jehová santo",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, santo",
        "hebrew": "יהוה קדוש",
        "aramaic": "ܝܗܘܗ ܩܕܝܫܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤒𐤃𐤔",
        "greek": "Κύριος Ἅγιος"
    },
    {
        "spanish": "Jehová verdadero",
        "description": "Ser Supremo eterno",
        "meaning": "Eterno, verdadero",
        "hebrew": "יהוה אמת",
        "aramaic": "ܝܗܘܗ ܫܪܪܐ",
        "phoenician": "𐤉𐤄𐤅𐤄 𐤀𐤌𐤕",
        "greek": "Κύριος ἀληθινός"
    },
    {
        "spanish": "Jeremías",
        "description": "Profeta que anunció la destrucción de Jerusalén",
        "meaning": "Yahvé exalta",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤉𐤓𐤌𐤉𐤄𐤅",
        "greek": ""
    },
    {
        "spanish": "Jesús Agua",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Agua",
        "hebrew": "ישוע מים",
        "aramaic": "ܝܫܘܥ ܡܝܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤉𐤌",
        "greek": "Ἰησοῦς Ὕδωρ"
    },
    {
        "spanish": "Jesús Altísimo",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Altísimo",
        "hebrew": "ישוע עליון",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍",
        "greek": "Ἰησοῦς Ὑψίστος"
    },
    {
        "spanish": "Jesús Altísimo eterno",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, eterno",
        "hebrew": "ישוע עליון עולם",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς Ὑψίστος Αἰώνιος"
    },
    {
        "spanish": "Jesús Altísimo exaltado",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, exaltado",
        "hebrew": "ישוע עליון",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤓𐤅𐤌",
        "greek": "Ἰησοῦς Ὑψίστος"
    },
    {
        "spanish": "Jesús Altísimo fiel",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, fiel",
        "hebrew": "ישוע עליון נאמן",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς Ὑψίστος πιστός"
    },
    {
        "spanish": "Jesús Altísimo glorioso",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, glorioso",
        "hebrew": "ישוע עליון מכובד",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Ὑψίστος ἔνδοξος"
    },
    {
        "spanish": "Jesús Altísimo grande",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, grande",
        "hebrew": "ישוע עליון גדול",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς Ὑψίστος μέγας"
    },
    {
        "spanish": "Jesús Altísimo justo",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, justo",
        "hebrew": "ישוע עליון צדיק",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Ὑψίστος δίκαιος"
    },
    {
        "spanish": "Jesús Altísimo poderoso",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, poderoso",
        "hebrew": "ישוע עליון גיבור",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς Ὑψίστος κραταιός"
    },
    {
        "spanish": "Jesús Altísimo santo",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, santo",
        "hebrew": "ישוע עליון קדוש",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Ὑψίστος Ἅγιος"
    },
    {
        "spanish": "Jesús Altísimo verdadero",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, Altísimo, verdadero",
        "hebrew": "ישוע עליון אמת",
        "aramaic": "ܝܫܘܥ ܥܠܝܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤋𐤉𐤅𐤍 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς Ὑψίστος ἀληθινός"
    },
    {
        "spanish": "Jesús Amor",
        "description": "Salvador Afecto divino.",
        "meaning": "Salvador, Amor",
        "hebrew": "ישוע אהבה",
        "aramaic": "ܝܫܘܥ ܚܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤄𐤁",
        "greek": "Ἰησοῦς ἀγάπη"
    },
    {
        "spanish": "Jesús Camino",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Camino",
        "hebrew": "ישוע דרך",
        "aramaic": "ܝܫܘܥ ܐܘܪܚܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤃𐤓𐤊",
        "greek": "Ἰησοῦς Ὁδός"
    },
    {
        "spanish": "Jesús Conocimiento",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Conocimiento",
        "hebrew": "ישוע דעת",
        "aramaic": "ܝܫܘܥ ܝܕܥܬܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤃𐤏𐤕",
        "greek": "Ἰησοῦς γνῶσις"
    },
    {
        "spanish": "Jesús Entendimiento",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Entendimiento",
        "hebrew": "ישוע בינה",
        "aramaic": "ܝܫܘܥ ܬܒܝܬܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤉𐤍𐤄",
        "greek": "Ἰησοῦς σύνεσις"
    },
    {
        "spanish": "Jesús Escudo",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Escudo",
        "hebrew": "ישוע מגן",
        "aramaic": "ܝܫܘܥ ܡܓܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤂𐤍",
        "greek": "Ἰησοῦς ἀσπίς"
    },
    {
        "spanish": "Jesús Esperanza",
        "description": "Salvador Confianza.",
        "meaning": "Salvador, Esperanza",
        "hebrew": "ישוע תקוה",
        "aramaic": "ܝܫܘܥ ܬܝܒܘܬܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤕𐤒𐤅𐤄",
        "greek": "Ἰησοῦς ἐλπίς"
    },
    {
        "spanish": "Jesús Fortaleza",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Fortaleza",
        "hebrew": "ישוע עוז",
        "aramaic": "ܝܫܘܥ ܥܘܙܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤆",
        "greek": "Ἰησοῦς ὀχύρωμα"
    },
    {
        "spanish": "Jesús Gloria",
        "description": "Salvador Majestad.",
        "meaning": "Salvador, Gloria",
        "hebrew": "ישוע כבוד",
        "aramaic": "ܝܫܘܥ ܫܘܒܚܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς δόξα"
    },
    {
        "spanish": "Jesús Gozo",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Gozo",
        "hebrew": "ישוע שמחה",
        "aramaic": "ܝܫܘܥ ܫܡܗܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤌𐤇",
        "greek": "Ἰησοῦς χαρά"
    },
    {
        "spanish": "Jesús Gracia",
        "description": "Salvador Favor divino.",
        "meaning": "Salvador, Gracia",
        "hebrew": "ישוע חן",
        "aramaic": "ܝܫܘܥ ܚܢܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤇𐤍",
        "greek": "Ἰησοῦς χάρις"
    },
    {
        "spanish": "Jesús Juez",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Juez",
        "hebrew": "ישוע שופט",
        "aramaic": "ܝܫܘܥ ܕܝܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤐𐤈",
        "greek": "Ἰησοῦς Κριτής"
    },
    {
        "spanish": "Jesús Justicia",
        "description": "Salvador Rectitud.",
        "meaning": "Salvador, Justicia",
        "hebrew": "ישוע צדק",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς δικαιοσύνη"
    },
    {
        "spanish": "Jesús Justicia eterna",
        "description": "Salvador Rectitud Personaje bíblico.",
        "meaning": "Salvador, Justicia, eterna",
        "hebrew": "ישוע צדק",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς δικαιοσύνη"
    },
    {
        "spanish": "Jesús Justicia fiel",
        "description": "Salvador Rectitud Personaje bíblico.",
        "meaning": "Salvador, Justicia, fiel",
        "hebrew": "ישוע צדק נאמן",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς δικαιοσύνη πιστός"
    },
    {
        "spanish": "Jesús Justicia gloriosa",
        "description": "Salvador Rectitud Personaje bíblico.",
        "meaning": "Salvador, Justicia, gloriosa",
        "hebrew": "ישוע צדק",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς δικαιοσύνη"
    },
    {
        "spanish": "Jesús Justicia grande",
        "description": "Salvador Rectitud Personaje bíblico.",
        "meaning": "Salvador, Justicia, grande",
        "hebrew": "ישוע צדק גדול",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς δικαιοσύνη μέγας"
    },
    {
        "spanish": "Jesús Justicia perfecta",
        "description": "Salvador Rectitud Personaje bíblico.",
        "meaning": "Salvador, Justicia, perfecta",
        "hebrew": "ישוע צדק",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤕𐤌",
        "greek": "Ἰησοῦς δικαιοσύνη"
    },
    {
        "spanish": "Jesús Justicia poderosa",
        "description": "Salvador Rectitud Personaje bíblico.",
        "meaning": "Salvador, Justicia, poderosa",
        "hebrew": "ישוע צדק כח",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς δικαιοσύνη δύναμις"
    },
    {
        "spanish": "Jesús Justicia santa",
        "description": "Salvador Rectitud Personaje bíblico.",
        "meaning": "Salvador, Justicia, santa",
        "hebrew": "ישוע צדק",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς δικαιοσύνη"
    },
    {
        "spanish": "Jesús Justicia verdadera",
        "description": "Salvador Rectitud Personaje bíblico.",
        "meaning": "Salvador, Justicia, verdadera",
        "hebrew": "ישוע צדק אמת",
        "aramaic": "ܝܫܘܥ ܨܕܩܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς δικαιοσύνη ἀλήθεια"
    },
    {
        "spanish": "Jesús Libertad",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Libertad",
        "hebrew": "ישוע פדה",
        "aramaic": "ܝܫܘܥ ܦܕܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤇𐤐𐤔",
        "greek": "Ἰησοῦς Ἐλευθερωτής"
    },
    {
        "spanish": "Jesús Libertador",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Libertador",
        "hebrew": "ישוע פדה",
        "aramaic": "ܝܫܘܥ ܦܕܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤐𐤋𐤈",
        "greek": "Ἰησοῦς Ἐλευθερωτής"
    },
    {
        "spanish": "Jesús Luz",
        "description": "Salvador Iluminación.",
        "meaning": "Salvador, Luz",
        "hebrew": "ישוע אור",
        "aramaic": "ܝܫܘܥ ܢܗܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤅𐤓",
        "greek": "Ἰησοῦς φῶς"
    },
    {
        "spanish": "Jesús Maestro",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Maestro",
        "hebrew": "ישוע",
        "aramaic": "ܝܫܘܥ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤁",
        "greek": "Ἰησοῦς"
    },
    {
        "spanish": "Jesús Misericordia",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Misericordia",
        "hebrew": "ישוע חסד",
        "aramaic": "ܝܫܘܥ ܪܚܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤇𐤎𐤃",
        "greek": "Ἰησοῦς ἔλεος"
    },
    {
        "spanish": "Jesús Pan",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Pan",
        "hebrew": "ישוע לחם",
        "aramaic": "ܝܫܘܥ ܠܚܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤋𐤇𐤌",
        "greek": "Ἰησοῦς Ἄρτος"
    },
    {
        "spanish": "Jesús Pastor",
        "description": "Salvador Cuidador.",
        "meaning": "Salvador, Pastor",
        "hebrew": "ישוע רעה",
        "aramaic": "ܝܫܘܥ ܪܥܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄",
        "greek": "Ἰησοῦς Ποιμήν"
    },
    {
        "spanish": "Jesús Pastor eterno",
        "description": "Salvador Cuidador Personaje bíblico.",
        "meaning": "Salvador, Pastor, eterno",
        "hebrew": "ישוע רעה עולם",
        "aramaic": "ܝܫܘܥ ܪܥܐ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς Ποιμήν Αἰώνιος"
    },
    {
        "spanish": "Jesús Pastor fiel",
        "description": "Salvador Cuidador Personaje bíblico.",
        "meaning": "Salvador, Pastor, fiel",
        "hebrew": "ישוע רעה נאמן",
        "aramaic": "ܝܫܘܥ ܪܥܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς Ποιμήν πιστός"
    },
    {
        "spanish": "Jesús Pastor glorioso",
        "description": "Salvador Cuidador Personaje bíblico.",
        "meaning": "Salvador, Pastor, glorioso",
        "hebrew": "ישוע רעה מכובד",
        "aramaic": "ܝܫܘܥ ܪܥܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Ποιμήν ἔνδοξος"
    },
    {
        "spanish": "Jesús Pastor grande",
        "description": "Salvador Cuidador Personaje bíblico.",
        "meaning": "Salvador, Pastor, grande",
        "hebrew": "ישוע רעה גדול",
        "aramaic": "ܝܫܘܥ ܪܥܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς Ποιμήν μέγας"
    },
    {
        "spanish": "Jesús Pastor justo",
        "description": "Salvador Cuidador Personaje bíblico.",
        "meaning": "Salvador, Pastor, justo",
        "hebrew": "ישוע רעה צדיק",
        "aramaic": "ܝܫܘܥ ܪܥܐ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Ποιμήν δίκαιος"
    },
    {
        "spanish": "Jesús Pastor poderoso",
        "description": "Salvador Cuidador Personaje bíblico.",
        "meaning": "Salvador, Pastor, poderoso",
        "hebrew": "ישוע רעה גיבור",
        "aramaic": "ܝܫܘܥ ܪܥܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς Ποιμήν κραταιός"
    },
    {
        "spanish": "Jesús Pastor santo",
        "description": "Salvador Cuidador Personaje bíblico.",
        "meaning": "Salvador, Pastor, santo",
        "hebrew": "ישוע רעה קדוש",
        "aramaic": "ܝܫܘܥ ܪܥܐ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Ποιμήν Ἅγιος"
    },
    {
        "spanish": "Jesús Pastor verdadero",
        "description": "Salvador Cuidador Personaje bíblico.",
        "meaning": "Salvador, Pastor, verdadero",
        "hebrew": "ישוע רעה אמת",
        "aramaic": "ܝܫܘܥ ܪܥܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς Ποιμήν ἀληθινός"
    },
    {
        "spanish": "Jesús Paz",
        "description": "Salvador Armonía.",
        "meaning": "Salvador, Paz",
        "hebrew": "ישוע שלום",
        "aramaic": "ܝܫܘܥ ܫܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤋𐤅𐤌",
        "greek": "Ἰησοῦς εἰρήνη"
    },
    {
        "spanish": "Jesús Poder",
        "description": "Salvador Autoridad.",
        "meaning": "Salvador, Poder",
        "hebrew": "ישוע כח",
        "aramaic": "ܝܫܘܥ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς δύναμις"
    },
    {
        "spanish": "Jesús Príncipe",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Príncipe",
        "hebrew": "ישוע שר",
        "aramaic": "ܝܫܘܥ ܫܪ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤓",
        "greek": "Ἰησοῦς Ἄρχων"
    },
    {
        "spanish": "Jesús Redentor",
        "description": "Salvador Rescatador.",
        "meaning": "Salvador, Redentor",
        "hebrew": "ישוע גואל",
        "aramaic": "ܝܫܘܥ ܓܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋",
        "greek": "Ἰησοῦς Λυτρωτής"
    },
    {
        "spanish": "Jesús Redentor eterno",
        "description": "Salvador Rescatador Personaje bíblico.",
        "meaning": "Salvador, Redentor, eterno",
        "hebrew": "ישוע גואל עולם",
        "aramaic": "ܝܫܘܥ ܓܠܐ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς Λυτρωτής Αἰώνιος"
    },
    {
        "spanish": "Jesús Redentor fiel",
        "description": "Salvador Rescatador Personaje bíblico.",
        "meaning": "Salvador, Redentor, fiel",
        "hebrew": "ישוע גואל נאמן",
        "aramaic": "ܝܫܘܥ ܓܠܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς Λυτρωτής πιστός"
    },
    {
        "spanish": "Jesús Redentor glorioso",
        "description": "Salvador Rescatador Personaje bíblico.",
        "meaning": "Salvador, Redentor, glorioso",
        "hebrew": "ישוע גואל מכובד",
        "aramaic": "ܝܫܘܥ ܓܠܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Λυτρωτής ἔνδοξος"
    },
    {
        "spanish": "Jesús Redentor grande",
        "description": "Salvador Rescatador Personaje bíblico.",
        "meaning": "Salvador, Redentor, grande",
        "hebrew": "ישוע גואל גדול",
        "aramaic": "ܝܫܘܥ ܓܠܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς Λυτρωτής μέγας"
    },
    {
        "spanish": "Jesús Redentor justo",
        "description": "Salvador Rescatador Personaje bíblico.",
        "meaning": "Salvador, Redentor, justo",
        "hebrew": "ישוע גואל צדיק",
        "aramaic": "ܝܫܘܥ ܓܠܐ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Λυτρωτής δίκαιος"
    },
    {
        "spanish": "Jesús Redentor poderoso",
        "description": "Salvador Rescatador Personaje bíblico.",
        "meaning": "Salvador, Redentor, poderoso",
        "hebrew": "ישוע גואל גיבור",
        "aramaic": "ܝܫܘܥ ܓܠܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς Λυτρωτής κραταιός"
    },
    {
        "spanish": "Jesús Redentor santo",
        "description": "Salvador Rescatador Personaje bíblico.",
        "meaning": "Salvador, Redentor, santo",
        "hebrew": "ישוע גואל קדוש",
        "aramaic": "ܝܫܘܥ ܓܠܐ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Λυτρωτής Ἅγιος"
    },
    {
        "spanish": "Jesús Redentor verdadero",
        "description": "Salvador Rescatador Personaje bíblico.",
        "meaning": "Salvador, Redentor, verdadero",
        "hebrew": "ישוע גואל אמת",
        "aramaic": "ܝܫܘܥ ܓܠܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς Λυτρωτής ἀληθινός"
    },
    {
        "spanish": "Jesús Refugio",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Refugio",
        "hebrew": "ישוע מחסה",
        "aramaic": "ܝܫܘܥ ܡܚܨܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤇𐤎𐤄",
        "greek": "Ἰησοῦς καταφύγιον"
    },
    {
        "spanish": "Jesús Rey",
        "description": "Salvador Soberano.",
        "meaning": "Salvador, Gobernante",
        "hebrew": "ישוע מלך",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊",
        "greek": "Ἰησοῦς Βασιλεύς"
    },
    {
        "spanish": "Jesús Rey de Israel",
        "description": "Salvador Soberano Pueblo de Dios.",
        "meaning": "Salvador, Gobernante, Pueblo",
        "hebrew": "ישוע מלך אמת ישראל",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Ἰησοῦς Βασιλεύς ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jesús Rey de gloria",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, gloria",
        "hebrew": "ישוע מלך אמת כבוד",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܫܪܪܐ ܫܘܒܚܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Βασιλεύς ἀληθινός δόξα"
    },
    {
        "spanish": "Jesús Rey de justicia",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, justicia",
        "hebrew": "ישוע מלך אמת צדק",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܫܪܪܐ ܨܕܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Βασιλεύς ἀληθινός δικαιοσύνη"
    },
    {
        "spanish": "Jesús Rey de los cielos",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, cielos",
        "hebrew": "ישוע מלך אמת קנא שמים",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܫܪܪܐ ܩܢܐ ܫܡܝܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤔𐤌𐤉𐤌",
        "greek": "Ἰησοῦς Βασιλεύς ἀληθινός ζηλωτής οὐρανοί"
    },
    {
        "spanish": "Jesús Rey de paz",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, paz",
        "hebrew": "ישוע מלך אמת שלום",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܫܪܪܐ ܫܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤔𐤋𐤅𐤌",
        "greek": "Ἰησοῦς Βασιλεύς ἀληθινός εἰρήνη"
    },
    {
        "spanish": "Jesús Rey de toda la tierra",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, toda",
        "hebrew": "ישוע מלך אמת ארץ",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܫܪܪܐ ܐܪܥܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤊𐤋 𐤀𐤓𐤑",
        "greek": "Ἰησοῦς Βασιλεύς ἀληθινός γῆ"
    },
    {
        "spanish": "Jesús Rey eterno",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, eterno",
        "hebrew": "ישוע מלך עולם",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς Βασιλεύς Αἰώνιος"
    },
    {
        "spanish": "Jesús Rey fiel",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, fiel",
        "hebrew": "ישוע מלך נאמן",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς Βασιλεύς πιστός"
    },
    {
        "spanish": "Jesús Rey glorioso",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, glorioso",
        "hebrew": "ישוע מלך מכובד",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Βασιλεύς ἔνδοξος"
    },
    {
        "spanish": "Jesús Rey grande",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, grande",
        "hebrew": "ישוע מלך גדול",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς Βασιλεύς μέγας"
    },
    {
        "spanish": "Jesús Rey justo",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, justo",
        "hebrew": "ישוע מלך צדיק",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Βασιλεύς δίκαιος"
    },
    {
        "spanish": "Jesús Rey poderoso",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, poderoso",
        "hebrew": "ישוע מלך גיבור",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς Βασιλεύς κραταιός"
    },
    {
        "spanish": "Jesús Rey santo",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, santo",
        "hebrew": "ישוע מלך קדוש",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Βασιλεύς Ἅγιος"
    },
    {
        "spanish": "Jesús Rey verdadero",
        "description": "Salvador Soberano Personaje bíblico.",
        "meaning": "Salvador, Gobernante, verdadero",
        "hebrew": "ישוע מלך אמת",
        "aramaic": "ܝܫܘܥ ܡܠܟܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς Βασιλεύς ἀληθινός"
    },
    {
        "spanish": "Jesús Roca",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Roca",
        "hebrew": "ישוע צור",
        "aramaic": "ܝܫܘܥ ܛܘܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤅𐤓",
        "greek": "Ἰησοῦς Πέτρα"
    },
    {
        "spanish": "Jesús Sabiduría",
        "description": "Salvador Conocimiento divino.",
        "meaning": "Salvador, Sabiduría",
        "hebrew": "ישוע חכמה",
        "aramaic": "ܝܫܘܥ ܚܟܡܬܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤇𐤊𐤌𐤄",
        "greek": "Ἰησοῦς Σοφία"
    },
    {
        "spanish": "Jesús Salvador",
        "description": "Salvador Libertador.",
        "meaning": "Salvador, Salvador",
        "hebrew": "ישוע ישועה",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏",
        "greek": "Ἰησοῦς Σωτήρ"
    },
    {
        "spanish": "Jesús Salvador eterno",
        "description": "Salvador Libertador Personaje bíblico.",
        "meaning": "Salvador, Salvador, eterno",
        "hebrew": "ישוע ישועה עולם",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς Σωτήρ Αἰώνιος"
    },
    {
        "spanish": "Jesús Salvador fiel",
        "description": "Salvador Libertador Personaje bíblico.",
        "meaning": "Salvador, Salvador, fiel",
        "hebrew": "ישוע ישועה נאמן",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς Σωτήρ πιστός"
    },
    {
        "spanish": "Jesús Salvador glorioso",
        "description": "Salvador Libertador Personaje bíblico.",
        "meaning": "Salvador, Salvador, glorioso",
        "hebrew": "ישוע ישועה מכובד",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Σωτήρ ἔνδοξος"
    },
    {
        "spanish": "Jesús Salvador grande",
        "description": "Salvador Libertador Personaje bíblico.",
        "meaning": "Salvador, Salvador, grande",
        "hebrew": "ישוע ישועה גדול",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς Σωτήρ μέγας"
    },
    {
        "spanish": "Jesús Salvador justo",
        "description": "Salvador Libertador Personaje bíblico.",
        "meaning": "Salvador, Salvador, justo",
        "hebrew": "ישוע ישועה צדיק",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Σωτήρ δίκαιος"
    },
    {
        "spanish": "Jesús Salvador poderoso",
        "description": "Salvador Libertador Personaje bíblico.",
        "meaning": "Salvador, Salvador, poderoso",
        "hebrew": "ישוע ישועה גיבור",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς Σωτήρ κραταιός"
    },
    {
        "spanish": "Jesús Salvador santo",
        "description": "Salvador Libertador Personaje bíblico.",
        "meaning": "Salvador, Salvador, santo",
        "hebrew": "ישוע ישועה קדוש",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Σωτήρ Ἅγιος"
    },
    {
        "spanish": "Jesús Salvador verdadero",
        "description": "Salvador Libertador Personaje bíblico.",
        "meaning": "Salvador, Salvador, verdadero",
        "hebrew": "ישוע ישועה אמת",
        "aramaic": "ܝܫܘܥ ܝܫܘܥܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς Σωτήρ ἀληθινός"
    },
    {
        "spanish": "Jesús Santidad",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, Santidad",
        "hebrew": "ישוע",
        "aramaic": "ܝܫܘܥ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς"
    },
    {
        "spanish": "Jesús Santo",
        "description": "Salvador Apartado para Dios.",
        "meaning": "Salvador, Santo",
        "hebrew": "ישוע קדוש",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Ἅγιος"
    },
    {
        "spanish": "Jesús Santo eterno",
        "description": "Salvador Apartado para Dios Personaje bíblico.",
        "meaning": "Salvador, Santo, eterno",
        "hebrew": "ישוע קדוש עולם",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς Ἅγιος Αἰώνιος"
    },
    {
        "spanish": "Jesús Santo fiel",
        "description": "Salvador Apartado para Dios Personaje bíblico.",
        "meaning": "Salvador, Santo, fiel",
        "hebrew": "ישוע קדוש נאמן",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς Ἅγιος πιστός"
    },
    {
        "spanish": "Jesús Santo glorioso",
        "description": "Salvador Apartado para Dios Personaje bíblico.",
        "meaning": "Salvador, Santo, glorioso",
        "hebrew": "ישוע קדוש מכובד",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Ἅγιος ἔνδοξος"
    },
    {
        "spanish": "Jesús Santo grande",
        "description": "Salvador Apartado para Dios Personaje bíblico.",
        "meaning": "Salvador, Santo, grande",
        "hebrew": "ישוע קדוש גדול",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς Ἅγιος μέγας"
    },
    {
        "spanish": "Jesús Santo justo",
        "description": "Salvador Apartado para Dios Personaje bíblico.",
        "meaning": "Salvador, Santo, justo",
        "hebrew": "ישוע קדוש צדיק",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Ἅγιος δίκαιος"
    },
    {
        "spanish": "Jesús Santo poderoso",
        "description": "Salvador Apartado para Dios Personaje bíblico.",
        "meaning": "Salvador, Santo, poderoso",
        "hebrew": "ישוע קדוש גיבור",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς Ἅγιος κραταιός"
    },
    {
        "spanish": "Jesús Santo temible",
        "description": "Salvador Apartado para Dios Personaje bíblico.",
        "meaning": "Salvador, Santo, temible",
        "hebrew": "ישוע קדוש",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤉𐤓𐤀",
        "greek": "Ἰησοῦς Ἅγιος"
    },
    {
        "spanish": "Jesús Santo verdadero",
        "description": "Salvador Apartado para Dios Personaje bíblico.",
        "meaning": "Salvador, Santo, verdadero",
        "hebrew": "ישוע קדוש אמת",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς Ἅγιος ἀληθινός"
    },
    {
        "spanish": "Jesús Señor",
        "description": "Salvador Autoridad.",
        "meaning": "Salvador, Gobernante",
        "hebrew": "ישוע אדון",
        "aramaic": "ܝܫܘܥ ܡܪܝܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄",
        "greek": "Ἰησοῦς Κύριος"
    },
    {
        "spanish": "Jesús Verdad",
        "description": "Salvador Realidad.",
        "meaning": "Salvador, Verdad",
        "hebrew": "ישוע אמת",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς ἀλήθεια"
    },
    {
        "spanish": "Jesús Vida",
        "description": "Salvador Existencia.",
        "meaning": "Salvador, Vida",
        "hebrew": "ישוע חיים",
        "aramaic": "ܝܫܘܥ ܚܝܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤇𐤉",
        "greek": "Ἰησοῦς ζωή"
    },
    {
        "spanish": "Jesús de los ejércitos",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, ejércitos",
        "hebrew": "ישוע אמת קנא צבאות",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα"
    },
    {
        "spanish": "Jesús de los ejércitos eterno",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, eterno",
        "hebrew": "ישוע אמת קנא צבאות עולם",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα Αἰώνιος"
    },
    {
        "spanish": "Jesús de los ejércitos exaltado",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, exaltado",
        "hebrew": "ישוע אמת קנא צבאות",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤓𐤅𐤌",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα"
    },
    {
        "spanish": "Jesús de los ejércitos fiel",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, fiel",
        "hebrew": "ישוע אמת קנא צבאות נאמן",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα πιστός"
    },
    {
        "spanish": "Jesús de los ejércitos glorioso",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, glorioso",
        "hebrew": "ישוע אמת קנא צבאות מכובד",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα ἔνδοξος"
    },
    {
        "spanish": "Jesús de los ejércitos grande",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, grande",
        "hebrew": "ישוע אמת קנא צבאות גדול",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα μέγας"
    },
    {
        "spanish": "Jesús de los ejércitos justo",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, justo",
        "hebrew": "ישוע אמת קנא צבאות צדיק",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα δίκαιος"
    },
    {
        "spanish": "Jesús de los ejércitos poderoso",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, poderoso",
        "hebrew": "ישוע אמת קנא צבאות גיבור",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα κραταιός"
    },
    {
        "spanish": "Jesús de los ejércitos santo",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, santo",
        "hebrew": "ישוע אמת קנא צבאות קדוש",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα Ἅγιος"
    },
    {
        "spanish": "Jesús de los ejércitos verdadero",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, ejércitos, verdadero",
        "hebrew": "ישוע אמת קנא צבאות אמת",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ ܩܢܐ ܨܒܘܬܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤁𐤀𐤅𐤕 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς ἀληθινός ζηλωτής στρατεύματα ἀληθινός"
    },
    {
        "spanish": "Jesús eterno",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, eterno",
        "hebrew": "ישוע עולם",
        "aramaic": "ܝܫܘܥ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς Αἰώνιος"
    },
    {
        "spanish": "Jesús exaltado",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, exaltado",
        "hebrew": "ישוע",
        "aramaic": "ܝܫܘܥ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤅𐤌",
        "greek": "Ἰησοῦς"
    },
    {
        "spanish": "Jesús fiel",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, fiel",
        "hebrew": "ישוע נאמן",
        "aramaic": "ܝܫܘܥ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς πιστός"
    },
    {
        "spanish": "Jesús glorioso",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, glorioso",
        "hebrew": "ישוע מכובד",
        "aramaic": "ܝܫܘܥ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς ἔνδοξος"
    },
    {
        "spanish": "Jesús grande",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, grande",
        "hebrew": "ישוע גדול",
        "aramaic": "ܝܫܘܥ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς μέγας"
    },
    {
        "spanish": "Jesús hijo de Abraham",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, Abraham",
        "hebrew": "ישוע בן אמת אברהם",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ ܐܒܪܗܡ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤁𐤓𐤄𐤌",
        "greek": "Ἰησοῦς Υἱός ἀληθινός Ἀβραάμ"
    },
    {
        "spanish": "Jesús hijo de Isaac",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, Isaac",
        "hebrew": "ישוע בן אמת יצחק",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ ܝܨܚܩ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤑𐤇𐤒",
        "greek": "Ἰησοῦς Υἱός ἀληθινός Ἰσαάκ"
    },
    {
        "spanish": "Jesús hijo de Israel",
        "description": "Salvador Personaje bíblico Pueblo de Dios.",
        "meaning": "Salvador, hijo, Pueblo",
        "hebrew": "ישוע בן אמת ישראל",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ ܝܫܪܐܠ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤓𐤀𐤋",
        "greek": "Ἰησοῦς Υἱός ἀληθινός Ἰσραήλ"
    },
    {
        "spanish": "Jesús hijo de Jacob",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, Jacob",
        "hebrew": "ישוע בן אמת יעקב",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ ܝܥܩܘܒ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤏𐤒𐤁",
        "greek": "Ἰησοῦς Υἱός ἀληθινός Ἰακώβ"
    },
    {
        "spanish": "Jesús hijo de Judá",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, Judá",
        "hebrew": "ישוע בן אמת",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤄𐤅𐤃𐤄",
        "greek": "Ἰησοῦς Υἱός ἀληθινός"
    },
    {
        "spanish": "Jesús hijo de gloria",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, gloria",
        "hebrew": "ישוע בן אמת כבוד",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ ܫܘܒܚܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Υἱός ἀληθινός δόξα"
    },
    {
        "spanish": "Jesús hijo de justicia",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, justicia",
        "hebrew": "ישוע בן אמת צדק",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ ܨܕܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Υἱός ἀληθινός δικαιοσύνη"
    },
    {
        "spanish": "Jesús hijo de la tierra",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, tierra",
        "hebrew": "ישוע בן אמת ארץ",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ ܐܪܥܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤓𐤑",
        "greek": "Ἰησοῦς Υἱός ἀληθινός γῆ"
    },
    {
        "spanish": "Jesús hijo de paz",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, paz",
        "hebrew": "ישוע בן אמת שלום",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ ܫܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤋𐤅𐤌",
        "greek": "Ἰησοῦς Υἱός ἀληθινός εἰρήνη"
    },
    {
        "spanish": "Jesús hijo del Creador",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀",
        "greek": "Ἰησοῦς Υἱός Κτίστης"
    },
    {
        "spanish": "Jesús hijo del Creador eterno",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא עולם",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ ܥܠܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤏𐤅𐤋𐤌",
        "greek": "Ἰησοῦς Υἱός Κτίστης Αἰώνιος"
    },
    {
        "spanish": "Jesús hijo del Creador exaltado",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤓𐤅𐤌",
        "greek": "Ἰησοῦς Υἱός Κτίστης"
    },
    {
        "spanish": "Jesús hijo del Creador fiel",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא נאמן",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς Υἱός Κτίστης πιστός"
    },
    {
        "spanish": "Jesús hijo del Creador glorioso",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא מכובד",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Υἱός Κτίστης ἔνδοξος"
    },
    {
        "spanish": "Jesús hijo del Creador grande",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא גדול",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ ܪܒܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤂𐤃𐤅𐤋",
        "greek": "Ἰησοῦς Υἱός Κτίστης μέγας"
    },
    {
        "spanish": "Jesús hijo del Creador justo",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא צדיק",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς Υἱός Κτίστης δίκαιος"
    },
    {
        "spanish": "Jesús hijo del Creador poderoso",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא גיבור",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς Υἱός Κτίστης κραταιός"
    },
    {
        "spanish": "Jesús hijo del Creador santo",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא קדוש",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Υἱός Κτίστης Ἅγιος"
    },
    {
        "spanish": "Jesús hijo del Creador verdadero",
        "description": "Salvador Personaje bíblico Hacedor.",
        "meaning": "Salvador, hijo, Creador",
        "hebrew": "ישוע בן בורא אמת",
        "aramaic": "ܝܫܘܥ ܒܪ ܒܪܐ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤁𐤓𐤀 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς Υἱός Κτίστης ἀληθινός"
    },
    {
        "spanish": "Jesús hijo del cielo",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, cielo",
        "hebrew": "ישוע בן שמים",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܡܝܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤌𐤉𐤌",
        "greek": "Ἰησοῦς Υἱός οὐρανός"
    },
    {
        "spanish": "Jesús hijo fiel",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, fiel",
        "hebrew": "ישוע בן נאמן",
        "aramaic": "ܝܫܘܥ ܒܪ ܢܡܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤌𐤍",
        "greek": "Ἰησοῦς Υἱός πιστός"
    },
    {
        "spanish": "Jesús hijo glorioso",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, glorioso",
        "hebrew": "ישוע בן מכובד",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܘܒܚܢܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Ἰησοῦς Υἱός ἔνδοξος"
    },
    {
        "spanish": "Jesús hijo poderoso",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, poderoso",
        "hebrew": "ישוע בן גיבור",
        "aramaic": "ܝܫܘܥ ܒܪ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς Υἱός κραταιός"
    },
    {
        "spanish": "Jesús hijo santo",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, santo",
        "hebrew": "ישוע בן קדוש",
        "aramaic": "ܝܫܘܥ ܒܪ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Υἱός Ἅγιος"
    },
    {
        "spanish": "Jesús hijo verdadero",
        "description": "Salvador Personaje bíblico Personaje bíblico.",
        "meaning": "Salvador, hijo, verdadero",
        "hebrew": "ישוע בן אמת",
        "aramaic": "ܝܫܘܥ ܒܪ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς Υἱός ἀληθινός"
    },
    {
        "spanish": "Jesús justo",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, justo",
        "hebrew": "ישוע צדיק",
        "aramaic": "ܝܫܘܥ ܨܕܝܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒",
        "greek": "Ἰησοῦς δίκαιος"
    },
    {
        "spanish": "Jesús mi Justicia",
        "description": "Salvador Personaje bíblico Rectitud.",
        "meaning": "Salvador, mi, Justicia",
        "hebrew": "ישוע חסד צדק",
        "aramaic": "ܝܫܘܥ ܪܚܡܐ ܨܕܩܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒 𐤋𐤉",
        "greek": "Ἰησοῦς ἐλεήμων δικαιοσύνη"
    },
    {
        "spanish": "Jesús mi Pastor",
        "description": "Salvador Personaje bíblico Cuidador.",
        "meaning": "Salvador, mi, Pastor",
        "hebrew": "ישוע חסד רעה",
        "aramaic": "ܝܫܘܥ ܪܚܡܐ ܪܥܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄 𐤋𐤉",
        "greek": "Ἰησοῦς ἐλεήμων Ποιμήν"
    },
    {
        "spanish": "Jesús mi Redentor",
        "description": "Salvador Personaje bíblico Rescatador.",
        "meaning": "Salvador, mi, Redentor",
        "hebrew": "ישוע חסד גואל",
        "aramaic": "ܝܫܘܥ ܪܚܡܐ ܓܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋 𐤋𐤉",
        "greek": "Ἰησοῦς ἐλεήμων Λυτρωτής"
    },
    {
        "spanish": "Jesús mi Rey",
        "description": "Salvador Personaje bíblico Soberano.",
        "meaning": "Salvador, mi, Gobernante",
        "hebrew": "ישוע חסד מלך",
        "aramaic": "ܝܫܘܥ ܪܚܡܐ ܡܠܟܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊 𐤋𐤉",
        "greek": "Ἰησοῦς ἐλεήμων Βασιλεύς"
    },
    {
        "spanish": "Jesús mi Salvador",
        "description": "Salvador Personaje bíblico Libertador.",
        "meaning": "Salvador, mi, Salvador",
        "hebrew": "ישוע חסד ישועה",
        "aramaic": "ܝܫܘܥ ܪܚܡܐ ܝܫܘܥܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏 𐤋𐤉",
        "greek": "Ἰησοῦς ἐλεήμων Σωτήρ"
    },
    {
        "spanish": "Jesús mi Santo",
        "description": "Salvador Personaje bíblico Apartado para Dios.",
        "meaning": "Salvador, mi, Santo",
        "hebrew": "ישוע חסד קדוש",
        "aramaic": "ܝܫܘܥ ܪܚܡܐ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔 𐤋𐤉",
        "greek": "Ἰησοῦς ἐλεήμων Ἅγιος"
    },
    {
        "spanish": "Jesús misericordioso",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, misericordioso",
        "hebrew": "ישוע חסד",
        "aramaic": "ܝܫܘܥ ܪܚܡܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤇𐤌",
        "greek": "Ἰησοῦς ἐλεήμων"
    },
    {
        "spanish": "Jesús poderoso",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, poderoso",
        "hebrew": "ישוע גיבור",
        "aramaic": "ܝܫܘܥ ܚܝܠܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Ἰησοῦς κραταιός"
    },
    {
        "spanish": "Jesús santo",
        "description": "Salvador Personaje bíblico.",
        "meaning": "Salvador, santo",
        "hebrew": "ישוע קדוש",
        "aramaic": "ܝܫܘܥ ܩܕܝܫܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤒𐤃𐤔",
        "greek": "Ἰησοῦς Ἅγιος"
    },
    {
        "spanish": "Jesús verdadero",
        "description": "Salvador Realidad.",
        "meaning": "Salvador, Verdad",
        "hebrew": "ישוע אמת",
        "aramaic": "ܝܫܘܥ ܫܪܪܐ",
        "phoenician": "𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤌𐤕",
        "greek": "Ἰησοῦς ἀληθινός"
    },
    {
        "spanish": "Otoniel",
        "description": "Primer juez de Israel",
        "meaning": "León del Eterno",
        "hebrew": "עתניאל",
        "aramaic": "ܥܬܢܝܐܠ",
        "phoenician": "𐤏𐤕𐤍𐤉𐤀𐤋",
        "greek": "Οθνιήλ"
    },
    {
        "spanish": "Pablo",
        "description": "Apóstol de los gentiles, autor de muchas epístolas",
        "meaning": "Pequeño, humilde",
        "hebrew": "שאול",
        "aramaic": "ܫܐܘܠ",
        "phoenician": "𐤔𐤀𐤅𐤋",
        "greek": "Παῦλος"
    },
    {
        "spanish": "Pedro",
        "description": "Apóstol del Salvador, líder de la iglesia primitiva",
        "meaning": "Piedra, roca",
        "hebrew": "כיפא",
        "aramaic": "ܟܝܦܐ",
        "phoenician": "𐤊𐤐𐤀",
        "greek": "Πέτρος"
    },
    {
        "spanish": "Peleg",
        "description": "Hijo de Eber, vivió durante la dispersión",
        "meaning": "División",
        "hebrew": "פלג",
        "aramaic": "ܦܠܓ",
        "phoenician": "𐤐𐤋𐤂",
        "greek": "Φάλεκ"
    },
    {
        "spanish": "Poncio Pilato",
        "description": "Gobernador romano que juzgó al Salvador",
        "meaning": "Pilato, romano",
        "hebrew": "פונטיוס פילטוס",
        "aramaic": "ܦܘܢܛܝܘܣ ܦܝܠܛܘܣ",
        "phoenician": "𐤐𐤍𐤈𐤉𐤅𐤎",
        "greek": "Πόντιος Πιλᾶτος"
    },
    {
        "spanish": "Potifar",
        "description": "Personaje bíblico.",
        "meaning": "Potifar",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤐𐤅𐤈𐤐𐤓",
        "greek": ""
    },
    {
        "spanish": "Raquel",
        "description": "Esposa amada de Jacob, madre de José y Benjamín",
        "meaning": "Oveja",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤓𐤇𐤋",
        "greek": ""
    },
    {
        "spanish": "Rebeca",
        "description": "Esposa de Isaac, madre de Jacob y Esaú",
        "meaning": "Unir, atar",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤓𐤁𐤒𐤄",
        "greek": ""
    },
    {
        "spanish": "Reu",
        "description": "Personaje bíblico.",
        "meaning": "Reu",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤓𐤏𐤅",
        "greek": ""
    },
    {
        "spanish": "Rubén",
        "description": "Hijo mayor de Jacob",
        "meaning": "He aquí un hijo",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤓𐤀𐤅𐤁𐤍",
        "greek": ""
    },
    {
        "spanish": "Rut",
        "description": "Moabita que se convirtió, antepasada del Mesías",
        "meaning": "Amiga, compañera",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤓𐤅𐤕",
        "greek": ""
    },
    {
        "spanish": "Salomón",
        "description": "Hijo de David, rey sabio que construyó el templo",
        "meaning": "Pacífico",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤋𐤌𐤄",
        "greek": ""
    },
    {
        "spanish": "Salé",
        "description": "Personaje bíblico.",
        "meaning": "Salé",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤋𐤄",
        "greek": ""
    },
    {
        "spanish": "Samuel",
        "description": "Profeta y juez que ungió a los primeros reyes",
        "meaning": "Nombre de Dios",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤌𐤅𐤀𐤋",
        "greek": ""
    },
    {
        "spanish": "Sansón",
        "description": "Juez con fuerza sobrehumortal",
        "meaning": "Como el sol",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤌𐤔𐤅𐤍",
        "greek": ""
    },
    {
        "spanish": "Santiago",
        "description": "Personaje bíblico.",
        "meaning": "Santiago",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤉𐤏𐤒𐤁",
        "greek": ""
    },
    {
        "spanish": "Sara",
        "description": "Esposa de Abraham, madre de Isaac en su vejez",
        "meaning": "Princesa",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤓𐤄",
        "greek": ""
    },
    {
        "spanish": "Saúl",
        "description": "Primer rey de Israel",
        "meaning": "Pedido, deseado",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤀𐤅𐤋",
        "greek": ""
    },
    {
        "spanish": "Sem",
        "description": "Hijo de Noé, ancestro de los semitas",
        "meaning": "Nombre, fama",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤌",
        "greek": ""
    },
    {
        "spanish": "Serug",
        "description": "Personaje bíblico.",
        "meaning": "Serug",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤓𐤅𐤂",
        "greek": ""
    },
    {
        "spanish": "Set",
        "description": "Hijo de Adán, nacido después de la muerte de Abel",
        "meaning": "Puesto, designado",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤕",
        "greek": ""
    },
    {
        "spanish": "Señor",
        "description": "Autoridad suprema",
        "meaning": "Gobernante",
        "hebrew": "אדון",
        "aramaic": "ܡܪܝܐ",
        "phoenician": "𐤀𐤋𐤄𐤉𐤊",
        "greek": "Κύριος"
    },
    {
        "spanish": "Señor Dios Altísimo",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, Altísimo",
        "hebrew": "אדון אלהים עליון",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܥܠܝܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋 𐤏𐤋𐤉𐤅𐤍",
        "greek": "Κύριος Θεός Ὑψίστος"
    },
    {
        "spanish": "Señor Dios Todopoderoso",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, Todopoderoso",
        "hebrew": "אדון אלהים גיבור",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܚܝܠܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋 𐤔𐤃𐤉",
        "greek": "Κύριος Θεός κραταιός"
    },
    {
        "spanish": "Señor Dios de gloria",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, gloria",
        "hebrew": "אדון אלהים אמת כבוד",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܫܪܪܐ ܫܘܒܚܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋𐤄𐤉 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Θεός ἀληθινός δόξα"
    },
    {
        "spanish": "Señor Dios de justicia",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, justicia",
        "hebrew": "אדון אלהים אמת צדק",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܫܪܪܐ ܨܕܩܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋𐤄𐤉 𐤑𐤃𐤒",
        "greek": "Κύριος Θεός ἀληθινός δικαιοσύνη"
    },
    {
        "spanish": "Señor Dios de misericordia",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, misericordia",
        "hebrew": "אדון אלהים אמת חסד",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܫܪܪܐ ܪܚܡܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋𐤄𐤉 𐤇𐤎𐤃",
        "greek": "Κύριος Θεός ἀληθινός ἔλεος"
    },
    {
        "spanish": "Señor Dios de paz",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, paz",
        "hebrew": "אדון אלהים אמת שלום",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܫܪܪܐ ܫܠܡܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋𐤄𐤉 𐤔𐤋𐤅𐤌",
        "greek": "Κύριος Θεός ἀληθινός εἰρήνη"
    },
    {
        "spanish": "Señor Dios de salvación",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, salvación",
        "hebrew": "אדון אלהים אמת",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋𐤄𐤉 𐤉𐤔𐤏",
        "greek": "Κύριος Θεός ἀληθινός"
    },
    {
        "spanish": "Señor Dios eterno",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, eterno",
        "hebrew": "אדון אלהים עולם",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܥܠܡܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋 𐤏𐤅𐤋𐤌",
        "greek": "Κύριος Θεός Αἰώνιος"
    },
    {
        "spanish": "Señor Dios verdadero",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, verdadero",
        "hebrew": "אדון אלהים אמת",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܫܪܪܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋𐤄𐤉𐤌 𐤀𐤌𐤕",
        "greek": "Κύριος Θεός ἀληθινός"
    },
    {
        "spanish": "Señor Dios viviente",
        "description": "Autoridad Ser Supremo Divino",
        "meaning": "Gobernante, Divino, viviente",
        "hebrew": "אדון אלהים חי",
        "aramaic": "ܡܪܝܐ ܐܠܗܐ ܚܝܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤀𐤋𐤄𐤉𐤌 𐤇𐤉",
        "greek": "Κύριος Θεός ζῶν"
    },
    {
        "spanish": "Señor Jesús Amor",
        "description": "Autoridad Salvador Afecto divino.",
        "meaning": "Gobernante, Salvador, Amor",
        "hebrew": "אדון ישוע אהבה",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܚܒܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤄𐤁",
        "greek": "Κύριος Ἰησοῦς ἀγάπη"
    },
    {
        "spanish": "Señor Jesús Camino",
        "description": "Autoridad Salvador Personaje bíblico.",
        "meaning": "Gobernante, Salvador, Camino",
        "hebrew": "אדון ישוע דרך",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܐܘܪܚܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤃𐤓𐤊",
        "greek": "Κύριος Ἰησοῦς Ὁδός"
    },
    {
        "spanish": "Señor Jesús Esperanza",
        "description": "Autoridad Salvador Confianza.",
        "meaning": "Gobernante, Salvador, Esperanza",
        "hebrew": "אדון ישוע תקוה",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܬܝܒܘܬܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤕𐤒𐤅𐤄",
        "greek": "Κύριος Ἰησοῦς ἐλπίς"
    },
    {
        "spanish": "Señor Jesús Gloria",
        "description": "Autoridad Salvador Majestad.",
        "meaning": "Gobernante, Salvador, Gloria",
        "hebrew": "אדון ישוע כבוד",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܫܘܒܚܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤊𐤁𐤅𐤃",
        "greek": "Κύριος Ἰησοῦς δόξα"
    },
    {
        "spanish": "Señor Jesús Juez",
        "description": "Autoridad Salvador Personaje bíblico.",
        "meaning": "Gobernante, Salvador, Juez",
        "hebrew": "אדון ישוע שופט",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܕܝܢܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤐𐤈",
        "greek": "Κύριος Ἰησοῦς Κριτής"
    },
    {
        "spanish": "Señor Jesús Justicia",
        "description": "Autoridad Salvador Rectitud.",
        "meaning": "Gobernante, Salvador, Justicia",
        "hebrew": "אדון ישוע צדק",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܨܕܩܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤑𐤃𐤒",
        "greek": "Κύριος Ἰησοῦς δικαιοσύνη"
    },
    {
        "spanish": "Señor Jesús Libertador",
        "description": "Autoridad Salvador Personaje bíblico.",
        "meaning": "Gobernante, Salvador, Libertador",
        "hebrew": "אדון ישוע פדה",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܦܕܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤐𐤋𐤈",
        "greek": "Κύριος Ἰησοῦς Ἐλευθερωτής"
    },
    {
        "spanish": "Señor Jesús Luz",
        "description": "Autoridad Salvador Iluminación.",
        "meaning": "Gobernante, Salvador, Luz",
        "hebrew": "אדון ישוע אור",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܢܗܪܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤅𐤓",
        "greek": "Κύριος Ἰησοῦς φῶς"
    },
    {
        "spanish": "Señor Jesús Maestro",
        "description": "Autoridad Salvador Personaje bíblico.",
        "meaning": "Gobernante, Salvador, Maestro",
        "hebrew": "אדון ישוע",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤁",
        "greek": "Κύριος Ἰησοῦς"
    },
    {
        "spanish": "Señor Jesús Misericordia",
        "description": "Autoridad Salvador Personaje bíblico.",
        "meaning": "Gobernante, Salvador, Misericordia",
        "hebrew": "אדון ישוע חסד",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܪܚܡܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤇𐤎𐤃",
        "greek": "Κύριος Ἰησοῦς ἔλεος"
    },
    {
        "spanish": "Señor Jesús Pastor",
        "description": "Autoridad Salvador Cuidador.",
        "meaning": "Gobernante, Salvador, Pastor",
        "hebrew": "אדון ישוע רעה",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܪܥܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤓𐤏𐤄",
        "greek": "Κύριος Ἰησοῦς Ποιμήν"
    },
    {
        "spanish": "Señor Jesús Paz",
        "description": "Autoridad Salvador Armonía.",
        "meaning": "Gobernante, Salvador, Paz",
        "hebrew": "אדון ישוע שלום",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܫܠܡܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤋𐤅𐤌",
        "greek": "Κύριος Ἰησοῦς εἰρήνη"
    },
    {
        "spanish": "Señor Jesús Poder",
        "description": "Autoridad Salvador Autoridad.",
        "meaning": "Gobernante, Salvador, Poder",
        "hebrew": "אדון ישוע כח",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܚܝܠܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤁𐤅𐤓",
        "greek": "Κύριος Ἰησοῦς δύναμις"
    },
    {
        "spanish": "Señor Jesús Príncipe",
        "description": "Autoridad Salvador Personaje bíblico.",
        "meaning": "Gobernante, Salvador, Príncipe",
        "hebrew": "אדון ישוע שר",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܫܪ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤔𐤓",
        "greek": "Κύριος Ἰησοῦς Ἄρχων"
    },
    {
        "spanish": "Señor Jesús Redentor",
        "description": "Autoridad Salvador Rescatador.",
        "meaning": "Gobernante, Salvador, Redentor",
        "hebrew": "אדון ישוע גואל",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܓܠܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤂𐤀𐤋",
        "greek": "Κύριος Ἰησοῦς Λυτρωτής"
    },
    {
        "spanish": "Señor Jesús Rey",
        "description": "Autoridad Salvador Soberano.",
        "meaning": "Gobernante, Salvador, Gobernante",
        "hebrew": "אדון ישוע מלך",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܡܠܟܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤌𐤋𐤊",
        "greek": "Κύριος Ἰησοῦς Βασιλεύς"
    },
    {
        "spanish": "Señor Jesús Sabiduría",
        "description": "Autoridad Salvador Conocimiento divino.",
        "meaning": "Gobernante, Salvador, Sabiduría",
        "hebrew": "אדון ישוע חכמה",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܚܟܡܬܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤇𐤊𐤌𐤄",
        "greek": "Κύριος Ἰησοῦς Σοφία"
    },
    {
        "spanish": "Señor Jesús Salvador",
        "description": "Autoridad Salvador Libertador.",
        "meaning": "Gobernante, Salvador, Salvador",
        "hebrew": "אדון ישוע ישועה",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܝܫܘܥܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤉𐤔𐤏",
        "greek": "Κύριος Ἰησοῦς Σωτήρ"
    },
    {
        "spanish": "Señor Jesús Verdad",
        "description": "Autoridad Salvador Realidad.",
        "meaning": "Gobernante, Salvador, Verdad",
        "hebrew": "אדון ישוע אמת",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܫܪܪܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤀𐤌𐤕",
        "greek": "Κύριος Ἰησοῦς ἀλήθεια"
    },
    {
        "spanish": "Señor Jesús Vida",
        "description": "Autoridad Salvador Existencia.",
        "meaning": "Gobernante, Salvador, Vida",
        "hebrew": "אדון ישוע חיים",
        "aramaic": "ܡܪܝܐ ܝܫܘܥ ܚܝܐ",
        "phoenician": "𐤀𐤃𐤍𐤉 𐤁𐤍 𐤉𐤄𐤅𐤄 𐤇𐤉",
        "greek": "Κύριος Ἰησοῦς ζωή"
    },
    {
        "spanish": "Silas",
        "description": "Personaje bíblico.",
        "meaning": "Silas",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤉𐤋𐤀",
        "greek": ""
    },
    {
        "spanish": "Simeón",
        "description": "Hijo de Jacob, fundador de una tribu",
        "meaning": "Oír",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤌𐤏𐤅𐤍",
        "greek": ""
    },
    {
        "spanish": "Simón",
        "description": "Nombre de varios personajes bíblicos",
        "meaning": "Oír",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤔𐤌𐤏𐤅𐤍",
        "greek": ""
    },
    {
        "spanish": "Timoteo",
        "description": "Compañero de Pablo en sus viajes",
        "meaning": "Honrando a Dios",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤕𐤉𐤌𐤕𐤉𐤅𐤎",
        "greek": ""
    },
    {
        "spanish": "Tito",
        "description": "Compañero de Pablo, líder en Creta",
        "meaning": "Honorable",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤈𐤉𐤈𐤅𐤎",
        "greek": ""
    },
    {
        "spanish": "Tomás",
        "description": "Apóstol conocido como Dídimo",
        "meaning": "Gemelo",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤕𐤀𐤅𐤌𐤀",
        "greek": ""
    },
    {
        "spanish": "Téraj",
        "description": "Personaje bíblico.",
        "meaning": "Téraj",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤕𐤓𐤇",
        "greek": ""
    },
    {
        "spanish": "Zabulón",
        "description": "Personaje bíblico.",
        "meaning": "Zabulón",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤆𐤁𐤋𐤅𐤍",
        "greek": ""
    },
    {
        "spanish": "Zaqueo",
        "description": "Recaudador de impuestos que se encontró con Jesús",
        "meaning": "Puro, limpio",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤆𐤊𐤉",
        "greek": ""
    },
    {
        "spanish": "Zilpa",
        "description": "Personaje bíblico.",
        "meaning": "Zilpa",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤆𐤋𐤐𐤄",
        "greek": ""
    },
    {
        "spanish": "Zípora",
        "description": "Esposa de Moisés, hija de Jetro",
        "meaning": "Pájaro",
        "hebrew": "",
        "aramaic": "",
        "phoenician": "𐤑𐤐𐤅𐤓𐤄",
        "greek": ""
    },
]

class Command(BaseCommand):
    help = "Load all biblical characters/names into the Character model (Hebrew, Aramaic, Phoenician, Greek)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be created without saving to the database.",
        )
        parser.add_argument(
            "--update",
            action="store_true",
            help="Update existing records if a matching phoenician value exists.",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete all existing Character records before loading.",
        )

    def handle(self, *args, **options):
        from library.texts.models import Character  

        dry_run = options["dry_run"]
        update = options["update"]
        clear = options["clear"]

        # Handle clear option
        if clear and not dry_run:
            deleted_count = Character.objects.count()
            Character.objects.all().delete()
            self.stdout.write(
                self.style.WARNING(
                    f"Deleted {deleted_count} existing Character records."
                )
            )

        created_count = 0
        updated_count = 0
        skipped_count = 0

        self.stdout.write(
            self.style.MIGRATE_HEADING(
                f"Loading {len(CHARACTERS)} entries "
                f"{'(DRY RUN)' if dry_run else ''}..."
            )
        )

        for entry in CHARACTERS:
            spanish_name = entry["spanish"]
            hebrew = entry["hebrew"]
            aramaic = entry["aramaic"]
            phoenician = entry["phoenician"]
            greek = entry["greek"]
            description = entry.get("description", "")
            meaning = entry.get("meaning", "")

            defaults = {
                "hebrew": hebrew,
                "aramaic": aramaic,
                "phoenician": phoenician,
                "greek": greek,
                "description": description,
                "meaning": meaning,
            }

            if dry_run:
                self.stdout.write(f"  [DRY RUN] Would create: {spanish_name!r}")
                created_count += 1
                continue

            if update:
                obj, was_created = Character.objects.update_or_create(
                    phoenician=phoenician,
                    defaults={
                        "hebrew": hebrew,
                        "aramaic": aramaic,
                        "greek": greek,
                        "description": description,
                        "meaning": meaning,
                    },
                )
                if was_created:
                    created_count += 1
                    self.stdout.write(f"  Created: {spanish_name!r}")
                else:
                    updated_count += 1
                    self.stdout.write(f"  Updated: {spanish_name!r}")
            else:
                # Default: skip duplicates, only create new
                if Character.objects.filter(phoenician=phoenician).exists():
                    skipped_count += 1
                else:
                    Character.objects.create(**defaults)
                    created_count += 1
                    self.stdout.write(f"  Created: {spanish_name!r}")

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone. Created: {created_count} | "
                f"Updated: {updated_count} | Skipped: {skipped_count}"
            )
        )