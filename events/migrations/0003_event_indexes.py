from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("events", "0002_enrollment"),
    ]

    operations = [
        migrations.AddIndex(
            model_name="event",
            index=models.Index(fields=["starts_at"], name="events_starts_idx"),
        ),
        migrations.AddIndex(
            model_name="event",
            index=models.Index(fields=["language"], name="events_lang_idx"),
        ),
        migrations.AddIndex(
            model_name="event",
            index=models.Index(fields=["location"], name="events_loc_idx"),
        ),
    ]
