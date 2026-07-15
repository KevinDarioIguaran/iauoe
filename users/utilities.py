from django.http import JsonResponse
from jazzmin.compat import reverse
    
def build_activation_link(request, token: str) -> str:
    return request.build_absolute_uri(
        reverse("users:activate", kwargs={"token": token})
    )
