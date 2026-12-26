from django.contrib.postgres.operations import UnaccentExtension
from django.db import migrations


def keep_one_primary_image(apps, schema_editor):
    """Prepara o banco para a restrição da próxima migração: fica a primeira da galeria."""
    PlaceImage = apps.get_model("explore", "PlaceImage")
    seen = set()
    repeated = []
    primaries = PlaceImage.objects.filter(is_primary=True).order_by(
        "place_id", "display_order", "-uploaded_at"
    )
    for pk, place_id in primaries.values_list("pk", "place_id"):
        if place_id in seen:
            repeated.append(pk)
        seen.add(place_id)
    PlaceImage.objects.filter(pk__in=repeated).update(is_primary=False)


class Migration(migrations.Migration):
    dependencies = [("explore", "0011_place_is_featured")]

    operations = [
        # Busca sem acento (PlaceQuerySet.search); não faz nada no SQLite
        UnaccentExtension(),
        migrations.RunPython(keep_one_primary_image, migrations.RunPython.noop),
    ]
