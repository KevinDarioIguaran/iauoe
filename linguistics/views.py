from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage
from django.utils.translation import gettext_lazy as _
from django.http import JsonResponse, Http404
from django.views.decorators.http import require_POST
from .models import SourceVersion
from .forms import SourceVersionForm, SearchForm


def index_view(request):
    form = SearchForm(request.GET)
    entries = []
    query = ''
    language = ''
    page_obj = None

    if form.is_valid():
        query = form.cleaned_data.get('query', '').strip()
        language = form.cleaned_data.get('language', '')

    if query:
        from linguistics.models import StrongEntry
        qs = StrongEntry.objects.all()
        if language:
            qs = qs.filter(language=language)
        qs = qs.filter(
            models.Q(number__icontains=query) |
            models.Q(lemma__text__icontains=query)
        ) if query else qs

        paginator = Paginator(qs, 50)
        page_number = request.GET.get('page')
        try:
            page_obj = paginator.get_page(page_number)
        except EmptyPage:
            page_obj = paginator.get_page(1)
        entries = page_obj

    context = {
        'form': form,
        'page_obj': page_obj,
        'entries': entries,
        'query': query,
        'language': language,
    }
    return render(request, 'linguistics/index.html', context)


def strongs_entry_list(request):
    return index_view(request)


def strongs_entry_detail(request, pk):
    from linguistics.models import StrongEntry
    try:
        entry = StrongEntry.objects.get(pk=pk)
    except StrongEntry.DoesNotExist:
        raise Http404(_("Entrada no encontrada"))

    context = {'entry': entry}
    return render(request, 'linguistics/strongs_entry_detail.html', context)


def strongs_entry_by_number(request, strong_number):
    from linguistics.models import StrongEntry
    strong_number = strong_number.strip().upper()
    try:
        entry = StrongEntry.objects.get(number=strong_number)
    except StrongEntry.DoesNotExist:
        raise Http404(_("Entrada no encontrada"))

    context = {'entry': entry}
    return render(request, 'linguistics/strongs_entry_detail.html', context)


@require_POST
def search_suggestions(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'suggestions': []})

    from linguistics.models import StrongEntry
    results = StrongEntry.objects.filter(
        models.Q(number__icontains=query) |
        models.Q(lemma__text__icontains=query)
    )[:10]

    suggestions = []
    for entry in results:
        suggestions.append({
            'id': entry.pk,
            'strong_number': entry.number,
            'language': entry.language,
            'url': f"/linguistics/strongs/{entry.pk}/"
        })

    return JsonResponse({'suggestions': suggestions})


@login_required
def source_version_list(request):
    versions = SourceVersion.objects.all().order_by('-imported_at')
    return render(request, 'linguistics/source_version_list.html', {'versions': versions})


@login_required
def source_version_create(request):
    if request.method == 'POST':
        form = SourceVersionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Versión de fuente creada exitosamente.'))
            return redirect('linguistics:source_version_list')
    else:
        form = SourceVersionForm()

    return render(request, 'linguistics/source_version_form.html', {
        'form': form,
        'title': _('Crear Versión de Fuente')
    })
