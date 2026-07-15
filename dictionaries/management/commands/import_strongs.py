import re
import xml.etree.ElementTree as ET
import logging
from datetime import datetime
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.db import transaction
from django.db.models import Q
from dictionaries.models import SourceVersion, StrongsEntry, Definition, Derivation, LexicalRelation, DerivationType

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'ETL pipeline for importing Strong Hebrew and Greek dictionaries from XML files'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Force reimport even if version exists')
        parser.add_argument('--clear', action='store_true', help='Delete all existing data')
        parser.add_argument('--reload', action='store_true', help='Delete all existing data and reload fresh data')
        parser.add_argument('--no-input', action='store_true', default=True, help='Skip confirmation prompts (default: True)')

    def handle(self, *args, **options):
        self.force = options['force']
        self.clear = options['clear']
        self.reload = options['reload']
        self.no_input = options['no_input']

        base_path = settings.BASE_DIR
        hebrew_file = base_path / 'dictionaries' / 'resources' / 'strongs' / 'hebrew' / 'strongshebrew.xml'
        greek_file = base_path / 'dictionaries' / 'resources' / 'strongs' / 'greek' / 'strongsgreek.xml'

        if not hebrew_file.exists():
            self.stdout.write(self.style.ERROR(f'Hebrew file not found: {hebrew_file}'))
            return

        if not greek_file.exists():
            self.stdout.write(self.style.ERROR(f'Greek file not found: {greek_file}'))
            return

        self.stdout.write('=== Starting Strong Dictionary ETL ===')

        try:
            if self.clear or self.reload:
                self.clear_existing_data()
                if self.clear:
                    self.stdout.write(self.style.SUCCESS('Clear operation completed'))
                    return

            source_version = self.get_or_create_source_version()

            self.stdout.write('\n--- Extracting Hebrew data ---')
            hebrew_data = self.extract_xml_data(hebrew_file, 'hebrew')
            self.stdout.write(f'Extracted {len(hebrew_data)} Hebrew entries')

            self.stdout.write('\n--- Extracting Greek data ---')
            greek_data = self.extract_xml_data(greek_file, 'greek')
            self.stdout.write(f'Extracted {len(greek_data)} Greek entries')

            self.stdout.write('\n--- Transforming and loading Hebrew data ---')
            hebrew_stats = self.transform_and_load(hebrew_data, source_version, 'H')

            self.stdout.write('\n--- Transforming and loading Greek data ---')
            greek_stats = self.transform_and_load(greek_data, source_version, 'G')

            self.stdout.write('\n=== Import Summary ===')
            self.stdout.write(f'Hebrew: {hebrew_stats["entries"]} entries, {hebrew_stats["definitions"]} definitions, {hebrew_stats["derivations"]} derivations, {hebrew_stats["lexical_relations"]} lexical relations')
            if hebrew_stats["problematic"] > 0:
                self.stdout.write(f'  Hebrew problematic entries: {hebrew_stats["problematic"]}')
            if hebrew_stats["textual_errors"] > 0:
                self.stdout.write(f'  Hebrew textual errors: {hebrew_stats["textual_errors"]}')

            self.stdout.write(f'Greek: {greek_stats["entries"]} entries, {greek_stats["definitions"]} definitions, {greek_stats["derivations"]} derivations, {greek_stats["lexical_relations"]} lexical relations')
            if greek_stats["problematic"] > 0:
                self.stdout.write(f'  Greek problematic entries: {greek_stats["problematic"]}')
            if greek_stats["textual_errors"] > 0:
                self.stdout.write(f'  Greek textual errors: {greek_stats["textual_errors"]}')

            operation = 'Reload' if self.reload else 'Import'
            self.stdout.write(self.style.SUCCESS(f'{operation} completed successfully'))

        except Exception as e:
            logger.exception('ETL failed')
            self.stdout.write(self.style.ERROR(f'ETL failed: {str(e)}'))

    def get_or_create_source_version(self):
        source_name = 'OpenScriptures'
        default_version = '1.0'

        existing = SourceVersion.objects.filter(name=source_name, version=default_version).first()

        if existing and not self.force:
            self.stdout.write(f'Source version {source_name} v{default_version} already exists. Use --force to reimport.')
            return existing

        if existing and self.force:
            self.stdout.write(f'Deleting existing version {source_name} v{default_version} for reimport...')
            existing.delete()

        source_version = SourceVersion.objects.create(
            name=source_name,
            version=default_version,
            metadata={
                'imported_by': 'management_command',
                'import_timestamp': datetime.now().isoformat()
            }
        )
        self.stdout.write(f'Created source version: {source_version}')
        return source_version

    def clear_existing_data(self):
        if not self.no_input:
            confirm = input('This will delete ALL existing Strong\'s dictionary data. Are you sure? (yes/no): ')
            if confirm.lower() != 'yes':
                self.stdout.write('Operation cancelled.')
                raise CommandError('Clear operation cancelled by user.')

        self.stdout.write('Clearing ALL Strong dictionary data...')

        with transaction.atomic():
            lexical_count = LexicalRelation.objects.count()
            LexicalRelation.objects.all().delete()
            self.stdout.write(f'  Deleted {lexical_count} LexicalRelation objects')

            derivation_count = Derivation.objects.count()
            Derivation.objects.all().delete()
            self.stdout.write(f'  Deleted {derivation_count} Derivation objects')

            definition_count = Definition.objects.count()
            Definition.objects.all().delete()
            self.stdout.write(f'  Deleted {definition_count} Definition objects')

            entry_count = StrongsEntry.objects.count()
            StrongsEntry.objects.all().delete()
            self.stdout.write(f'  Deleted {entry_count} StrongsEntry objects')

            version_count = SourceVersion.objects.count()
            SourceVersion.objects.all().delete()
            self.stdout.write(f'  Deleted {version_count} SourceVersion objects')

        self.stdout.write(self.style.SUCCESS('ALL data cleared successfully'))

    def extract_xml_data(self, file_path, language):
        data = {}

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()

            if language == 'greek':
                data = self._extract_greek_xml(root)
            elif language == 'hebrew':
                data = self._extract_hebrew_xml(root)
            else:
                raise ValueError(f"Unsupported language: {language}")

        except ET.ParseError as e:
            logger.error(f"XML parsing error for {language}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error extracting {language} XML data: {e}")
            raise

        return data

    def _extract_greek_xml(self, root):
        data = {}

        for entry in root.findall('.//entry'):
            strongs_attr = entry.get('strongs')
            if not strongs_attr:
                continue

            strong_num = int(strongs_attr.lstrip('0') or '0')
            strong_number = f"G{strong_num}"

            entry_data = {}

            strongs_elem = entry.find('strongs')
            if strongs_elem is not None and strongs_elem.text:
                entry_data['strongs'] = strongs_elem.text.strip()

            greek_elem = entry.find('greek')
            if greek_elem is not None:
                unicode_attr = greek_elem.get('unicode')
                translit_attr = greek_elem.get('translit')
                beta_attr = greek_elem.get('BETA')

                if unicode_attr:
                    entry_data['lemma'] = unicode_attr
                elif beta_attr:
                    entry_data['lemma'] = beta_attr
                else:
                    entry_data['lemma'] = ''

                if translit_attr:
                    entry_data['translit'] = translit_attr

            pron_elem = entry.find('pronunciation')
            if pron_elem is not None:
                pron_val = pron_elem.get('strongs')
                if pron_val:
                    entry_data['pron'] = pron_val

            deriv_elem = entry.find('strongs_derivation')
            if deriv_elem is not None:
                entry_data['derivation'] = self._get_greek_element_text_with_refs(deriv_elem)

            strongs_def_elem = entry.find('strongs_def')
            if strongs_def_elem is not None:
                entry_data['strongs_def'] = self._get_plain_text(strongs_def_elem)

            kjv_def_elem = entry.find('kjv_def')
            if kjv_def_elem is not None:
                entry_data['kjv_def'] = self._get_plain_text(kjv_def_elem)

            data[strong_number] = entry_data

        return data

    def _extract_hebrew_xml(self, root):
        data = {}
        ns_uri = 'http://www.bibletechnologies.net/2003/OSIS/namespace'

        for div in root.findall(f'.//{{{ns_uri}}}div[@type="entry"]'):
            w_elem = div.find(f'{{{ns_uri}}}w')
            if w_elem is None:
                continue

            strong_number = w_elem.get('ID')
            if not strong_number:
                continue

            entry_data = {}
            extra_data = {}

            lemma = w_elem.get('lemma', '').strip()
            if not lemma:
                lemma = (w_elem.text or '').strip()
            entry_data['lemma'] = lemma

            xlit = w_elem.get('xlit', '').strip()
            if xlit:
                entry_data['xlit'] = xlit

            pos = w_elem.get('POS', '').strip()
            if pos:
                extra_data['pos'] = pos

            notes = div.findall(f'.//{{{ns_uri}}}note[@type="exegesis"]')
            derivation_parts = []
            for note in notes:
                text = self._get_hebrew_element_text_with_refs(note, ns_uri)
                if text:
                    derivation_parts.append(text)
            if derivation_parts:
                entry_data['derivation'] = ' '.join(derivation_parts)

            definitions = []

            explanation_note = div.find(f'{{{ns_uri}}}note[@type="explanation"]')
            if explanation_note is not None:
                text = self._get_plain_text(explanation_note)
                if text:
                    definitions.append(text)

            list_elem = div.find(f'{{{ns_uri}}}list')
            if list_elem is not None:
                for item in list_elem.findall(f'{{{ns_uri}}}item'):
                    text = self._get_plain_text(item)
                    if text:
                        definitions.append(text)

            if definitions:
                entry_data['strongs_def'] = ' '.join(definitions)

            translation_note = div.find(f'.//{{{ns_uri}}}note[@type="translation"]')
            if translation_note is not None and translation_note.text:
                entry_data['kjv_def'] = translation_note.text.strip()

            if extra_data:
                entry_data['extra_data'] = extra_data

            data[strong_number] = entry_data

        return data

    def _get_plain_text(self, element):
        if element is None:
            return ''
        return re.sub(r'\s+', ' ', ''.join(element.itertext())).strip()

    def _get_hebrew_element_text_with_refs(self, element, ns_uri):
        if element is None:
            return ''
        parts = []
        for node in element.iter():
            local_tag = node.tag.split('}')[-1] if '}' in node.tag else node.tag
            if node.text:
                parts.append(node.text)
            if local_tag == 'w':
                src = node.get('src', '').strip()
                if src:
                    try:
                        parts.append(f'H{int(src)}')
                    except ValueError:
                        pass
            if node.tail and node is not element:
                parts.append(node.tail)
        return re.sub(r'\s+', ' ', ' '.join(parts)).strip()

    def _get_greek_element_text_with_refs(self, element):
        if element is None:
            return ''
        parts = []
        for node in element.iter():
            local_tag = node.tag.split('}')[-1] if '}' in node.tag else node.tag
            if node.text:
                parts.append(node.text)
            if local_tag == 'strongsref':
                lang = node.get('language', '').upper()
                prefix = 'G' if lang == 'GREEK' else 'H'
                strongs_val = node.get('strongs', '').strip().lstrip('0')
                if strongs_val:
                    try:
                        parts.append(f'{prefix}{int(strongs_val)}')
                    except ValueError:
                        pass
            if node.tail and node is not element:
                parts.append(node.tail)
        return re.sub(r'\s+', ' ', ' '.join(parts)).strip()

    def transform_and_load(self, raw_data, source_version, language):
        stats = {
            'entries': 0,
            'definitions': 0,
            'derivations': 0,
            'lexical_relations': 0,
            'errors': 0,
            'problematic': 0,
            'textual_errors': 0
        }

        strong_number_to_entry = {}
        problematic_entries = []
        chunk_size = 500
        entries_list = list(raw_data.items())

        for i in range(0, len(entries_list), chunk_size):
            chunk = entries_list[i:i + chunk_size]

            with transaction.atomic():
                for strong_number, word_data in chunk:
                    try:
                        normalized_sn = self.normalize_strong_number(strong_number, language)
                        if not normalized_sn:
                            logger.warning(f"[{language}] Invalid strong number: {strong_number}")
                            stats['errors'] += 1
                            continue

                        if self._is_problematic_entry(normalized_sn, word_data):
                            problematic_entries.append(normalized_sn)
                            stats['problematic'] += 1
                            logger.warning(f"[{language}] Problematic entry detected: {normalized_sn}")

                        entry = self.create_entry(normalized_sn, word_data, source_version, language)
                        strong_number_to_entry[normalized_sn] = entry
                        stats['entries'] += 1

                    except Exception as e:
                        logger.error(f"[{language}] Error processing {strong_number}: {str(e)}")
                        stats['errors'] += 1

            if (i + chunk_size) % 1000 == 0 or i + chunk_size >= len(entries_list):
                self.stdout.write(f'  Processed {min(i + chunk_size, len(entries_list))} entries...')

        self.stdout.write('  Creating definitions and derivations...')

        for i in range(0, len(entries_list), chunk_size):
            chunk = entries_list[i:i + chunk_size]

            with transaction.atomic():
                for strong_number, word_data in chunk:
                    normalized_sn = self.normalize_strong_number(strong_number, language)
                    if not normalized_sn or normalized_sn not in strong_number_to_entry:
                        continue

                    entry = strong_number_to_entry[normalized_sn]

                    stats['definitions'] += self.create_definitions(entry, word_data)

                    derivation_stats = self.create_derivations(entry, word_data, strong_number_to_entry, language)
                    stats['derivations'] += derivation_stats['derivations']
                    stats['lexical_relations'] += derivation_stats['lexical_relations']
                    stats['textual_errors'] += derivation_stats.get('textual_errors', 0)

        if problematic_entries:
            logger.info(f"[{language}] Found {len(problematic_entries)} problematic entries: {', '.join(problematic_entries[:10])}{'...' if len(problematic_entries) > 10 else ''}")

        if stats['errors'] > 0:
            self.stdout.write(self.style.WARNING(f'  {stats["errors"]} errors encountered during import'))
        if stats['problematic'] > 0:
            self.stdout.write(self.style.WARNING(f'  {stats["problematic"]} problematic entries detected'))
        if stats['textual_errors'] > 0:
            self.stdout.write(self.style.WARNING(f'  {stats["textual_errors"]} textual errors detected'))

        return stats

    def _is_problematic_entry(self, strong_number, word_data):
        if not word_data.get('lemma'):
            return True
        if len(word_data.get('strongs_def', '').strip()) < 5:
            return True
        if strong_number in ['H10', 'G10']:
            return True
        if 'miswritten' in word_data.get('derivation', '').lower():
            return True
        return False

    def create_entry(self, strong_number, word_data, source_version, language):
        extra_data = {}
        reserved_keys = {'lemma', 'xlit', 'translit', 'pron', 'derivation', 'strongs_def', 'kjv_def', 'strongs', 'extra_data'}
        for key, value in word_data.items():
            if key not in reserved_keys:
                extra_data[key] = value

        if 'extra_data' in word_data and isinstance(word_data['extra_data'], dict):
            extra_data.update(word_data['extra_data'])

        if language == 'H':
            transliteration = word_data.get('xlit', '')
            pronunciation = word_data.get('pron', '')
        else:
            transliteration = word_data.get('translit', '')
            pronunciation = word_data.get('pron', '')

        lemma = word_data.get('lemma', '').strip()
        if not lemma:
            lemma = f'{"Greek" if language == "G" else "Hebrew"} Word {strong_number}'
            logger.warning(f"[{language}] Missing lemma for {strong_number}, using fallback: {lemma}")

        try:
            entry = StrongsEntry.objects.get(
                strong_number=strong_number,
                language=language,
                source_version=source_version
            )
            entry.lemma = lemma
            entry.transliteration = transliteration
            entry.pronunciation = pronunciation
            entry.extra_data = extra_data
            entry.is_active = True
            entry.save()
            return entry
        except StrongsEntry.DoesNotExist:
            existing_active = StrongsEntry.objects.filter(
                strong_number=strong_number,
                language=language,
                is_active=True
            ).first()

            if existing_active:
                existing_active.is_active = False
                existing_active.save()
                logger.info(f"Deactivated existing {existing_active.strong_number} from source {existing_active.source_version}")

            return StrongsEntry.objects.create(
                strong_number=strong_number,
                language=language,
                source_version=source_version,
                lemma=lemma,
                transliteration=transliteration,
                pronunciation=pronunciation,
                extra_data=extra_data,
                is_active=True
            )

    def create_definitions(self, entry, word_data):
        count = 0

        strongs_def = word_data.get('strongs_def', '').strip()
        if strongs_def:
            Definition.objects.get_or_create(entry=entry, source='strongs', text=strongs_def)
            count += 1

        kjv_def = word_data.get('kjv_def', '').strip()
        if kjv_def:
            Definition.objects.get_or_create(entry=entry, source='kjv', text=kjv_def)
            count += 1

        return count

    def create_derivations(self, entry, word_data, strong_number_to_entry, language):
        stats = {'derivations': 0, 'lexical_relations': 0, 'textual_errors': 0}
        derivation_text = word_data.get('derivation', '').strip()

        if not derivation_text:
            return stats

        derivation_type = self.detect_derivation_type(derivation_text)
        parsed_relations = self.parse_related_entries_semantic(derivation_text, language)

        if parsed_relations:
            for relation in parsed_relations:
                normalized_related = self.normalize_strong_number(relation['strong'], language)
                if not normalized_related:
                    continue

                related_entry = strong_number_to_entry.get(normalized_related)
                if related_entry is None:
                    related_entry = StrongsEntry.objects.filter(
                        strong_number=normalized_related,
                        is_active=True
                    ).first()

                if related_entry:
                    try:
                        _, created = Derivation.objects.update_or_create(
                            entry=entry,
                            related_entry=related_entry,
                            text=derivation_text,
                            type=derivation_type,
                            defaults={
                                'metadata': {
                                    'parsed_from': 'derivation_field',
                                    'relation_type': relation['type']
                                }
                            }
                        )
                        if created:
                            stats['derivations'] += 1
                    except Exception as e:
                        logger.warning(f"Skipping duplicate derivation for {entry.strong_number} -> {related_entry.strong_number}: {str(e)}")

                    if entry.id != related_entry.id:
                        relation_type_str = self.map_derivation_type_to_relation_type(relation['type'])
                        if relation_type_str:
                            try:
                                LexicalRelation.objects.get(
                                    from_entry=entry,
                                    to_entry=related_entry,
                                    relation_type=relation_type_str
                                )
                            except LexicalRelation.DoesNotExist:
                                metadata = {
                                    'source': 'derivation_parsing',
                                    'original_text': derivation_text,
                                    'semantic_type': relation['type']
                                }

                                if relation['type'] == 'MISWRITTEN_FOR':
                                    metadata.update({
                                        'textual_error': True,
                                        'error_type': 'miswritten',
                                        'note': 'Textual corruption or scribal error detected in derivation'
                                    })
                                    logger.info(f"Detected textual error: {entry.strong_number} miswritten for {related_entry.strong_number}")
                                    stats['textual_errors'] += 1

                                try:
                                    LexicalRelation.objects.create(
                                        from_entry=entry,
                                        to_entry=related_entry,
                                        relation_type=relation_type_str,
                                        is_symmetric=False,
                                        metadata=metadata
                                    )
                                    stats['lexical_relations'] += 1
                                except Exception as e:
                                    logger.warning(f"Skipping duplicate lexical relation {entry.strong_number} -> {related_entry.strong_number}: {str(e)}")
        else:
            try:
                _, created = Derivation.objects.update_or_create(
                    entry=entry,
                    text=derivation_text,
                    type=derivation_type,
                    defaults={'metadata': {'parsed_from': 'derivation_field'}}
                )
                if created:
                    stats['derivations'] += 1
            except Exception as e:
                logger.warning(f"Skipping duplicate derivation for {entry.strong_number}: {str(e)}")

        return stats

    def detect_derivation_type(self, derivation_text):
        text_lower = derivation_text.lower()
        if re.search(r'\broot\b', text_lower):
            return DerivationType.ROOT
        if re.search(r'\b(from|of|derived|compound|corresponding)\b', text_lower):
            return DerivationType.LINGUISTIC
        return DerivationType.UNKNOWN

    def parse_related_entries_semantic(self, derivation_text, language):
        relations = []

        patterns = [
            (r'(?:from|derived\s+from)\s+(?:[HG])?(\d+)', 'DERIVED_FROM'),
            (r'(?:the\s+)?same\s+as\s+(?:[HG])?(\d+)', 'SAME_AS'),
            (r'root\s+(?:of\s+)?(?:[HG])?(\d+)', 'ROOT_OF'),
            (r'related\s+(?:to\s+)?(?:[HG])?(\d+)', 'RELATED'),
            (r'(?:compare|cf\.?|see)\s+(?:[HG])?(\d+)', 'COMPARE'),
            (r'compound\s+of\s+(?:[HG])?(\d+)', 'COMPOUND_OF'),
            (r'corresponding\s+to\s+(?:[HG])?(\d+)', 'DERIVED_FROM'),
            (r'miswritten\s+(?:for\s+)?(?:[HG])?(\d+)', 'MISWRITTEN_FOR'),
            (r'(?:corrupt\s+(?:for|of)|corruption\s+of)\s+(?:[HG])?(\d+)', 'MISWRITTEN_FOR'),
            (r'(?:error\s+for|textual\s+error)\s+(?:[HG])?(\d+)', 'MISWRITTEN_FOR'),
        ]

        seen = set()
        for pattern, relation_type in patterns:
            for match in re.finditer(pattern, derivation_text, re.IGNORECASE):
                for group in match.groups():
                    if group:
                        try:
                            num = int(group)
                        except ValueError:
                            continue
                        strong_number = f"{language}{num}"
                        key = (strong_number, relation_type)
                        if key not in seen:
                            seen.add(key)
                            relations.append({'strong': strong_number, 'type': relation_type})

        if not relations:
            for match in re.finditer(r'\b([HG])(\d+)\b', derivation_text):
                prefix = match.group(1)
                num = match.group(2)
                try:
                    strong_number = f"{prefix}{int(num)}"
                except ValueError:
                    continue
                key = (strong_number, 'RELATED')
                if key not in seen:
                    seen.add(key)
                    relations.append({'strong': strong_number, 'type': 'RELATED'})

        return relations

    def map_derivation_type_to_relation_type(self, semantic_type):
        mapping = {
            'DERIVED_FROM': 'derivation',
            'SAME_AS': 'equivalent',
            'ROOT_OF': 'root',
            'RELATED': 'related',
            'COMPARE': 'comparison',
            'COMPOUND_OF': 'compound',
            'MISWRITTEN_FOR': 'variant',
        }
        return mapping.get(semantic_type, 'related')

    def normalize_strong_number(self, strong_number, language):
        if not strong_number:
            return None
        strong_number = str(strong_number).strip().upper()
        match = re.search(r'\d+', strong_number)
        if not match:
            return None
        try:
            number = int(match.group())
        except ValueError:
            return None
        return f"{language}{number}"