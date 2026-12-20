from django import template

register = template.Library()


@register.filter
def page_window(page):
    """Page numbers with ellipses: 1 … 4 5 6 … 12 (Django's elided range, one page each side)."""
    return list(page.paginator.get_elided_page_range(page.number, on_each_side=1, on_ends=1))


@register.simple_tag(takes_context=True)
def page_url(context, param, number):
    """Current query string with only `param` changed, so other filters and pagers keep their place."""
    query = context['request'].GET.copy()
    query[param] = number
    return f'?{query.urlencode()}'
