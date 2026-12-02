from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0013_stdprofile_masters_admission"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="stdprofile",
            name="masters_admitted",
        ),
        migrations.RemoveField(
            model_name="stdprofile",
            name="masters_percentage",
        ),
    ]
