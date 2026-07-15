from django.http import Http404

class HideAdminMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/admin"):
            user = request.user

            if not user.is_authenticated:
                raise Http404()

            if not user.is_staff and not user.is_superuser:
                raise Http404()

        return self.get_response(request)
