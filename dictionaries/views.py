from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.utils.translation import gettext_lazy as _
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import StrongsEntry, Definition, Derivation, LexicalRelation, SourceVersion
from .forms import (
    StrongsEntryForm, DefinitionForm, DerivationForm, 
    LexicalRelationForm, SourceVersionForm, SearchForm
)


def index_view(request):
    form = SearchForm(request.GET)
    entries = StrongsEntry.objects.select_related('source_version').prefetch_related(
        'definitions', 'derivations', 'lexical_relations_from', 'lexical_relations_to'
    ).order_by('language', 'strong_number')
    
    if form.is_valid():
        query = form.cleaned_data.get('query')
        language = form.cleaned_data.get('language')
        source_version = form.cleaned_data.get('source_version')
        
        if query:
            entries = entries.filter(
                Q(strong_number__icontains=query) |
                Q(lemma__icontains=query) |
                Q(transliteration__icontains=query)
            )
        
        if language:
            lang_map = {'he': 'H', 'el': 'G'}
            strong_lang = lang_map.get(language)
            if strong_lang:
                entries = entries.filter(language=strong_lang)
        
        if source_version:
            entries = entries.filter(source_version=source_version)
    
    paginator = Paginator(entries, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'entries': page_obj,
    }
    return render(request, 'dictionaries/index.html', context)

def strongs_entry_list(request):
    return index_view(request)


def strongs_entry_detail(request, pk):
    entry = get_object_or_404(
        StrongsEntry.objects.select_related('source_version').prefetch_related(
            'definitions',
            'derivations__related_entry',
            'lexical_relations_from__to_entry',
            'lexical_relations_to__from_entry',
        ),
        pk=pk
    )

    context = {
        'entry': entry,
        'definitions': entry.definitions.all(),
        'derivations': entry.derivations.all(),
        'lexical_relations_from': entry.lexical_relations_from.all(),
        'lexical_relations_to': entry.lexical_relations_to.all(),
    }
    return render(request, 'dictionaries/strongs_entry_detail.html', context)


@login_required
def strongs_entry_create(request):
    if request.method == 'POST':
        form = StrongsEntryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Entrada Strong creada exitosamente.'))
            return redirect('dictionaries:strongs_entry_list')
    else:
        form = StrongsEntryForm()
    
    return render(request, 'dictionaries/strongs_entry_form.html', {'form': form, 'title': _('Crear Entrada Strong')})


@login_required
def strongs_entry_update(request, pk):
    entry = get_object_or_404(StrongsEntry, pk=pk)
    
    if request.method == 'POST':
        form = StrongsEntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            messages.success(request, _('Entrada Strong actualizada exitosamente.'))
            return redirect('dictionaries:strongs_entry_detail', pk=entry.pk)
    else:
        form = StrongsEntryForm(instance=entry)
    
    return render(request, 'dictionaries/strongs_entry_form.html', {
        'form': form, 
        'title': _('Editar Entrada Strong'),
        'entry': entry
    })


@login_required
def strongs_entry_delete(request, pk):
    entry = get_object_or_404(StrongsEntry, pk=pk)
    
    if request.method == 'POST':
        entry.delete()
        messages.success(request, _('Entrada Strong eliminada exitosamente.'))
        return redirect('dictionaries:strongs_entry_list')
    
    return render(request, 'dictionaries/strongs_entry_confirm_delete.html', {'entry': entry})


@login_required
def definition_create(request, entry_pk):
    entry = get_object_or_404(StrongsEntry, pk=entry_pk)
    
    if request.method == 'POST':
        form = DefinitionForm(request.POST)
        if form.is_valid():
            definition = form.save(commit=False)
            definition.entry = entry
            definition.save()
            messages.success(request, _('Definición creada exitosamente.'))
            return redirect('dictionaries:strongs_entry_detail', pk=entry.pk)
    else:
        form = DefinitionForm()
    
    return render(request, 'dictionaries/definition_form.html', {
        'form': form, 
        'title': _('Agregar Definición'),
        'entry': entry
    })


@login_required
def definition_update(request, pk):
    definition = get_object_or_404(Definition.objects.select_related('entry'), pk=pk)
    
    if request.method == 'POST':
        form = DefinitionForm(request.POST, instance=definition)
        if form.is_valid():
            form.save()
            messages.success(request, _('Definición actualizada exitosamente.'))
            return redirect('dictionaries:strongs_entry_detail', pk=definition.entry.pk)
    else:
        form = DefinitionForm(instance=definition)
    
    return render(request, 'dictionaries/definition_form.html', {
        'form': form, 
        'title': _('Editar Definición'),
        'definition': definition,
        'entry': definition.entry
    })


@login_required
def definition_delete(request, pk):
    definition = get_object_or_404(Definition.objects.select_related('entry'), pk=pk)
    
    if request.method == 'POST':
        entry_pk = definition.entry.pk
        definition.delete()
        messages.success(request, _('Definición eliminada exitosamente.'))
        return redirect('dictionaries:strongs_entry_detail', pk=entry_pk)
    
    return render(request, 'dictionaries/definition_confirm_delete.html', {'definition': definition})


@login_required
def derivation_create(request, entry_pk):
    entry = get_object_or_404(StrongsEntry, pk=entry_pk)
    
    if request.method == 'POST':
        form = DerivationForm(request.POST)
        if form.is_valid():
            derivation = form.save(commit=False)
            derivation.entry = entry
            derivation.save()
            messages.success(request, _('Derivación creada exitosamente.'))
            return redirect('dictionaries:strongs_entry_detail', pk=entry.pk)
    else:
        form = DerivationForm()
    
    return render(request, 'dictionaries/derivation_form.html', {
        'form': form, 
        'title': _('Agregar Derivación'),
        'entry': entry
    })


@login_required
def derivation_update(request, pk):
    derivation = get_object_or_404(Derivation.objects.select_related('entry'), pk=pk)
    
    if request.method == 'POST':
        form = DerivationForm(request.POST, instance=derivation)
        if form.is_valid():
            form.save()
            messages.success(request, _('Derivación actualizada exitosamente.'))
            return redirect('dictionaries:strongs_entry_detail', pk=derivation.entry.pk)
    else:
        form = DerivationForm(instance=derivation)
    
    return render(request, 'dictionaries/derivation_form.html', {
        'form': form, 
        'title': _('Editar Derivación'),
        'derivation': derivation,
        'entry': derivation.entry
    })


@login_required
def derivation_delete(request, pk):
    derivation = get_object_or_404(Derivation.objects.select_related('entry'), pk=pk)
    
    if request.method == 'POST':
        entry_pk = derivation.entry.pk
        derivation.delete()
        messages.success(request, _('Derivación eliminada exitosamente.'))
        return redirect('dictionaries:strongs_entry_detail', pk=entry_pk)
    
    return render(request, 'dictionaries/derivation_confirm_delete.html', {'derivation': derivation})


@login_required
def lexical_relation_create(request, entry_pk):
    entry = get_object_or_404(StrongsEntry, pk=entry_pk)
    
    if request.method == 'POST':
        form = LexicalRelationForm(request.POST)
        if form.is_valid():
            relation = form.save(commit=False)
            relation.from_entry = entry
            relation.save()
            messages.success(request, _('Relación léxica creada exitosamente.'))
            return redirect('dictionaries:strongs_entry_detail', pk=entry.pk)
    else:
        form = LexicalRelationForm()
    
    return render(request, 'dictionaries/lexical_relation_form.html', {
        'form': form, 
        'title': _('Agregar Relación Léxica'),
        'entry': entry
    })


@login_required
def lexical_relation_update(request, pk):
    relation = get_object_or_404(LexicalRelation.objects.select_related('from_entry'), pk=pk)
    
    if request.method == 'POST':
        form = LexicalRelationForm(request.POST, instance=relation)
        if form.is_valid():
            form.save()
            messages.success(request, _('Relación léxica actualizada exitosamente.'))
            return redirect('dictionaries:strongs_entry_detail', pk=relation.from_entry.pk)
    else:
        form = LexicalRelationForm(instance=relation)
    
    return render(request, 'dictionaries/lexical_relation_form.html', {
        'form': form, 
        'title': _('Editar Relación Léxica'),
        'relation': relation,
        'entry': relation.from_entry
    })


@login_required
def lexical_relation_delete(request, pk):
    relation = get_object_or_404(LexicalRelation.objects.select_related('from_entry'), pk=pk)
    
    if request.method == 'POST':
        entry_pk = relation.from_entry.pk
        relation.delete()
        messages.success(request, _('Relación léxica eliminada exitosamente.'))
        return redirect('dictionaries:strongs_entry_detail', pk=entry_pk)
    
    return render(request, 'dictionaries/lexical_relation_confirm_delete.html', {'relation': relation})


@login_required
def source_version_list(request):
    versions = SourceVersion.objects.all().order_by('-imported_at')
    return render(request, 'dictionaries/source_version_list.html', {'versions': versions})


@login_required
def source_version_create(request):
    if request.method == 'POST':
        form = SourceVersionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Versión de fuente creada exitosamente.'))
            return redirect('dictionaries:source_version_list')
    else:
        form = SourceVersionForm()
    
    return render(request, 'dictionaries/source_version_form.html', {
        'form': form, 
        'title': _('Crear Versión de Fuente')
    })


@require_POST
def search_suggestions(request):
    query = request.GET.get('q', '')
    if len(query) < 2:
        return JsonResponse({'suggestions': []})

    entries = StrongsEntry.objects.filter(
        Q(strong_number__icontains=query) |
        Q(lemma__icontains=query) |
        Q(transliteration__icontains=query)
    ).select_related('source_version')[:10]

    suggestions = [
        {
            'id': entry.id,
            'strong_number': entry.strong_number,
            'lemma': entry.lemma,
            'transliteration': entry.transliteration,
            'language': entry.get_language_display(),
            'url': f"/dictionaries/strongs/{entry.id}/"
        }
        for entry in entries
    ]

    return JsonResponse({'suggestions': suggestions})


def codex_view(request):
    return render(request, 'dictionaries/codex.html')


def strongs_entry_by_number(request, strong_number):
    from library.texts.models import VerseWord, VerseTranslation
    from django_dev_toolkit.models import Language

    strong_number = strong_number.strip().upper()
    entry = get_object_or_404(
        StrongsEntry.objects.select_related('source_version').prefetch_related(
            'definitions',
            'derivations__related_entry',
            'lexical_relations_from__to_entry',
            'lexical_relations_to__from_entry',
        ),
        strong_number=strong_number
    )

    lang_code = request.GET.get('lang', '')
    related_translations = []
    if lang_code:
        try:
            lang = Language.objects.get(code=lang_code)
            verse_words = VerseWord.objects.filter(strongs_number__iexact=strong_number).select_related('verse')[:20]
            verse_ids = [vw.verse_id for vw in verse_words]
            related_translations = VerseTranslation.objects.filter(
                verse_id__in=verse_ids,
                language=lang
            ).select_related('verse__chapter__book')[:10]
        except (Language.DoesNotExist, Exception):
            pass

    context = {
        'entry': entry,
        'definitions': entry.definitions.all(),
        'derivations': entry.derivations.all(),
        'lexical_relations_from': entry.lexical_relations_from.all(),
        'lexical_relations_to': entry.lexical_relations_to.all(),
        'lang_code': lang_code,
        'related_translations': related_translations,
    }
    return render(request, 'dictionaries/strongs_entry_detail.html', context)


def codex_detail_view(request, pk):
    entry = get_object_or_404(
        StrongsEntry.objects.select_related('source_version', 'morphology').prefetch_related(
            'definitions',
            'derivations__related_entry',
            'lexical_relations_from__to_entry',
            'lexical_relations_to__from_entry',
            'morphology_derived',
        ),
        pk=pk
    )

    context = {
        'entry': entry,
        'definitions': entry.definitions.all(),
        'derivations': entry.derivations.all(),
        'lexical_from': entry.lexical_relations_from.all(),
        'lexical_to': entry.lexical_relations_to.all(),
        'morphology': getattr(entry, 'morphology', None),
        'derived_from': entry.morphology_derived.all(),
    }
    return render(request, 'dictionaries/codex.html', context)


@require_POST
def codex_search_view(request):
    query = request.POST.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'suggestions': []})

    entries = StrongsEntry.objects.filter(
        Q(strong_number__icontains=query) |
        Q(lemma__icontains=query) |
        Q(transliteration__icontains=query)
    ).select_related('source_version', 'morphology')[:15]

    results = []
    for entry in entries:
        morphology = getattr(entry, 'morphology', None)
        results.append({
            'id': entry.id,
            'strong_number': entry.strong_number,
            'lemma': entry.lemma,
            'transliteration': entry.transliteration or '',
            'language': entry.get_language_display(),
            'language_code': entry.language,
            'grammatical_type': morphology.get_grammatical_type_display() if morphology else '',
            'gender': morphology.get_gender_display() if morphology and morphology.gender else '',
            'number': morphology.get_number_display() if morphology and morphology.number else '',
            'hebrew_stem': morphology.get_hebrew_stem_display() if morphology and morphology.hebrew_stem else '',
            'definitions': [
                {'source': d.source, 'text': d.text}
                for d in entry.definitions.all()[:3]
            ],
        })

    return JsonResponse({'suggestions': results})
