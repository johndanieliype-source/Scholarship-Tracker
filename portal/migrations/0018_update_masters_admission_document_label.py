from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0017_stdprofile_identity_proof"),
    ]

    operations = [
        migrations.AlterField(
            model_name="appldocument",
            name="document_name",
            field=models.CharField(
                max_length=30,
                choices=[
                    ("BACHELORS_MARKS_CARD", "Bachelor's Marks Card"),
                    ("MASTERS_MARKS_CARD", "Master's Marks Card"),
                    ("MASTERS_ADMISSION_PROOF", "Master's Course Admission Proof or Student ID Card"),
                    ("ID_PROOF", "General Identity Proof"),
                ],
            ),
        ),
    ]
