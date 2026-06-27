"""Paginación que permite al frontend pedir más resultados con ?page_size=."""
from rest_framework.pagination import PageNumberPagination


class PaginacionFlexible(PageNumberPagination):
    page_size = 100
    page_size_query_param = "page_size"
    max_page_size = 2000
