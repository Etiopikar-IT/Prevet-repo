from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import News
from .serializers import NewsSerializer


class NewsViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public, read-only news feed.

    - list: GET /api/news/
    - retrieve: GET /api/news/:slug/
    """

    serializer_class = NewsSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"
    queryset = News.objects.filter(is_published=True)