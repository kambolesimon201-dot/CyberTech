from django.db import migrations, models
import django.db.models.deletion


def add_starter_courses(apps, schema_editor):
    Course = apps.get_model("academy", "Course")
    courses = [
        ("Python for Everyone", "Development", "Beginner", "6 weeks", "Write your first programs and build a foundation you can take anywhere.", "Maya Chen", "violet", "⌘", True),
        ("Web Development Fundamentals", "Development", "Beginner", "8 weeks", "Turn ideas into responsive websites with HTML, CSS, and JavaScript.", "Jordan Lee", "blue", "</>", True),
        ("Data Analytics with Python", "Data", "Intermediate", "7 weeks", "Find the story in data using Python, pandas, and real-world datasets.", "Avery Brooks", "orange", "▥", False),
        ("Introduction to Artificial Intelligence", "Data", "Beginner", "5 weeks", "Understand AI concepts and create your first machine-learning model.", "Sam Rivera", "pink", "✧", True),
        ("Product Design Essentials", "Design", "Beginner", "4 weeks", "Learn user-centered design and create clear, useful digital experiences.", "Riley Morgan", "green", "◒", False),
        ("Cybersecurity Foundations", "Security", "Beginner", "6 weeks", "Build practical security awareness and learn to protect digital systems.", "Taylor Kim", "navy", "⌁", True),
        ("Cloud Computing Basics", "Development", "Intermediate", "5 weeks", "Explore cloud concepts and deploy your first application with confidence.", "Casey Patel", "blue", "☁", False),
        ("SQL & Database Design", "Data", "Beginner", "4 weeks", "Query, organize, and model information with practical SQL projects.", "Drew Wilson", "orange", "▤", False),
    ]
    Course.objects.bulk_create(
        Course(
            title=title,
            category=category,
            level=level,
            duration=duration,
            description=description,
            instructor=instructor,
            art_style=art_style,
            art_symbol=art_symbol,
            is_featured=featured,
        )
        for title, category, level, duration, description, instructor, art_style, art_symbol, featured in courses
    )


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Course",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=140)),
                ("category", models.CharField(choices=[("Development", "Development"), ("Data", "Data & AI"), ("Design", "Design"), ("Security", "Cybersecurity")], max_length=24)),
                ("level", models.CharField(choices=[("Beginner", "Beginner"), ("Intermediate", "Intermediate"), ("Advanced", "Advanced")], max_length=24)),
                ("duration", models.CharField(max_length=40)),
                ("description", models.CharField(max_length=240)),
                ("instructor", models.CharField(max_length=100)),
                ("art_style", models.CharField(default="violet", max_length=24)),
                ("art_symbol", models.CharField(default="✳", max_length=8)),
                ("rating", models.DecimalField(decimal_places=1, default=4.9, max_digits=2)),
                ("is_featured", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-is_featured", "title"]},
        ),
        migrations.CreateModel(
            name="Enrollment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("email", models.EmailField(max_length=254)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("course", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="enrollments", to="academy.course")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddConstraint(
            model_name="enrollment",
            constraint=models.UniqueConstraint(fields=("course", "email"), name="unique_course_enrollment"),
        ),
        migrations.RunPython(add_starter_courses, migrations.RunPython.noop),
    ]
