from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0015_remove_stdprofile_percentage"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="stdprofile",
            name="masters_admit_card",
        ),
        migrations.AlterField(
            model_name="appldocument",
            name="document_name",
            field=models.CharField(
                max_length=30,
                choices=[
                    ("BACHELORS_MARKS_CARD", "Bachelor's Marks Card"),
                    ("MASTERS_MARKS_CARD", "Master's Marks Card"),
                    ("MASTERS_ADMISSION_PROOF", "Master's Admit Card / ID Card"),
                    ("ID_PROOF", "Identity Proof"),
                ],
            ),
        ),
    ]
