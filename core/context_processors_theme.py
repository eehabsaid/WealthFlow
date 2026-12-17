from core.services.themes import theme_context


def themes(request):
    return theme_context(request)
