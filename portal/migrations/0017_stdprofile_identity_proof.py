from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0016_remove_stdprofile_masters_admit_card_and_update_document_choices"),
    ]

    operations = [
        migrations.AddField(
            model_name="stdprofile",
            name="identity_proof",
            field=models.FileField(
                blank=True,
                null=True,
                upload_to="identity_proofs/",
                verbose_name="Identity Proof (Aadhaar / Passport / Student ID)",
            ),
        ),
        migrations.AlterField(
            model_name="appldocument",
            name="document_name",
            field=models.CharField(
                max_length=30,
                choices=[
                    ("BACHELORS_MARKS_CARD", "Bachelor's Marks Card"),
                    ("MASTERS_MARKS_CARD", "Master's Marks Card"),
                    ("MASTERS_ADMISSION_PROOF", "Master's Course Admit Card"),
                    ("ID_PROOF", "Identity Proof"),
                ],
            ),
        ),
    ]
