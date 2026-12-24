from django.db import migrations, models


def add_course_previews(apps, schema_editor):
    Course = apps.get_model("academy", "Course")
    previews = {
        "Python for Everyone": "https://www.youtube-nocookie.com/embed/rfscVS0vtbw",
        "Web Development Fundamentals": "https://www.youtube-nocookie.com/embed/G3e-cpL7ofc",
        "SQL & Database Design": "https://www.youtube-nocookie.com/embed/HXV3zeQKqGY",
    }
    for title, video_url in previews.items():
        Course.objects.filter(title=title).update(video_embed_url=video_url)


class Migration(migrations.Migration):
    dependencies = [
        ("academy", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="course",
            name="video_embed_url",
            field=models.URLField(
                blank=True,
                help_text="Use an HTTPS YouTube privacy-enhanced or Vimeo embed URL.",
            ),
        ),
        migrations.RunPython(add_course_previews, migrations.RunPython.noop),
    ]
