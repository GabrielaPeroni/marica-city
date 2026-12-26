from django import template
from django.utils.safestring import mark_safe

register = template.Library()


class CaptureNode(template.Node):
    def __init__(self, nodelist, name):
        self.nodelist = nodelist
        self.name = name

    def render(self, context):
        # Já escapado ao renderizar; strip() devolveria str comum e escaparia de novo
        value = mark_safe(self.nodelist.render(context).strip())  # noqa: S308
        context[self.name] = value
        return value


@register.tag
def capture(parser, token):
    """{% capture as name %}...{% endcapture %}: mostra o conteúdo e o guarda em `name`.

    Um {% block %} só pode aparecer uma vez no template; assim o título e a descrição
    da página também servem às tags Open Graph.
    """
    try:
        _, keyword, name = token.split_contents()
    except ValueError:
        keyword = None
    if keyword != "as":
        raise template.TemplateSyntaxError("Use {% capture as name %}")
    nodelist = parser.parse(("endcapture",))
    parser.delete_first_token()
    return CaptureNode(nodelist, name)


@register.simple_tag(takes_context=True)
def absolute_url(context, url):
    """URL completa, como pedem as redes sociais; a que já é completa não muda."""
    request = context.get("request")
    return request.build_absolute_uri(url) if request else url
