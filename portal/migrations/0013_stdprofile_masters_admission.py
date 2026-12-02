from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0012_remove_applrecord_unique_student_scholarship_application_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="stdprofile",
            name="masters_admitted",
            field=models.BooleanField(default=False, verbose_name="Already admitted to a Master's course"),
        ),
        migrations.AddField(
            model_name="stdprofile",
            name="masters_percentage",
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True, verbose_name="Master's percentage achieved so far"),
        ),
        migrations.AddField(
            model_name="stdprofile",
            name="masters_admit_card",
            field=models.FileField(blank=True, null=True, upload_to="admit_cards/masters/", verbose_name="Master's Course Admit Card"),
        ),
    ]
