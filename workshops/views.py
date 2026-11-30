from django.http import HttpResponse

def placeholder_view(request, *args, **kwargs):
    return HttpResponse("Placeholder")
