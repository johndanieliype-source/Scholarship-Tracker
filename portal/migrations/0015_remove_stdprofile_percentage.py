from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0014_remove_masters_admission_toggle_fields"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="stdprofile",
            name="percentage",
        ),
    ]
