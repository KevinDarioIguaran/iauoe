from library.texts.models import Codex


def codex_list(request):
    return {'codex_list': Codex.objects.all()}
