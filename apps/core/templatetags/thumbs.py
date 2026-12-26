from django import template

from apps.core.thumbnails import placeholder_uri, share_image_url, thumbnail_url

register = template.Library()


@register.filter
def thumb(field, width):
    """{{ image|thumb:960 }} -> URL of a WebP copy at most 960px wide."""
    return thumbnail_url(field, int(width))


@register.filter
def share_image(field):
    """{{ image|share_image }} -> URL of the JPEG copy for link previews."""
    return share_image_url(field)


@register.filter
def srcset(field, widths):
    """{{ image|srcset:"480,960" }} -> "url 480w, url 960w"."""
    if not field:
        return ""
    return ", ".join(
        f"{thumbnail_url(field, int(w))} {int(w)}w" for w in str(widths).split(",")
    )


@register.filter
def placeholder(field):
    """style="{{ image|placeholder }}" -> fundo borrado da própria foto enquanto carrega."""
    uri = placeholder_uri(field)
    return f"background-image: url({uri})" if uri else ""
