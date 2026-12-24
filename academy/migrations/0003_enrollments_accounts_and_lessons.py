import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


LESSON_CONTENT = {
    "Development": [
        {
            "title": "Start with the building blocks",
            "summary": "Set up a small project and understand how code turns an idea into a working program.",
            "objectives": "Identify the main parts of a small program\nExplain how a project is organized\nRun and change a starter example",
            "notes": (
                "A good first project is deliberately small. Start with one clear goal, such as "
                "displaying a message or calculating a total. Break that goal into inputs, steps, "
                "and an output.\n\n"
                "Keep files organized by purpose. Read errors from the first line that points to "
                "your own code, make one change at a time, and run the project again. Version "
                "control gives you safe checkpoints as you experiment.\n\n"
                "Try it: change a starter program, predict its output, run it, and write down "
                "what surprised you."
            ),
        },
        {
            "title": "Write, test, and improve",
            "summary": "Practice the core tools used to build, debug, and maintain software.",
            "objectives": "Trace a problem into smaller steps\nUse debugging to find a cause\nTest a change before keeping it",
            "notes": (
                "Reliable software grows through short cycles: make a small change, run it, check "
                "the result, and keep or undo the change. Give names to values and functions that "
                "explain their purpose.\n\n"
                "When a result is wrong, reproduce it consistently, inspect the values around the "
                "problem, and compare what the program did with what you expected. A useful test "
                "checks a normal case and an edge case.\n\n"
                "Try it: add one behavior to your starter project and write down a test that would "
                "catch it breaking."
            ),
        },
        {
            "title": "Build a small working project",
            "summary": "Bring the course ideas together in a project you can explain and extend.",
            "objectives": "Plan a small software feature\nBuild and verify the feature\nDescribe one improvement for the next version",
            "notes": (
                "Choose a project with a single useful outcome. Sketch the user journey, list the "
                "smallest steps needed, then build each step separately. Save working checkpoints "
                "so experiments are easy to reverse.\n\n"
                "Before calling it finished, run through the project as a new user. Check expected "
                "inputs, an empty or unusual input, and the main output. Record what works and "
                "what you would improve next.\n\n"
                "Reflection: explain the problem, your approach, the hardest bug, and what you "
                "learned from solving it."
            ),
        },
    ],
    "Data": [
        {
            "title": "Ask a useful data question",
            "summary": "Learn what a dataset represents and turn curiosity into a clear question.",
            "objectives": "Describe rows, fields, and data types\nSpot missing or inconsistent values\nWrite a focused analysis question",
            "notes": (
                "Start by asking what each row represents, what each column means, where the "
                "information came from, and when it was collected. Check units, duplicates, "
                "missing values, and whether categories use consistent names.\n\n"
                "A useful question is specific enough to investigate and neutral enough not to "
                "assume its answer. Keep a note of the data's limits so a pattern is not mistaken "
                "for proof of cause.\n\n"
                "Try it: choose three fields in a practice dataset, define them in plain language, "
                "and write one question you can answer from those fields."
            ),
        },
        {
            "title": "Explore and check the evidence",
            "summary": "Use queries, calculations, and visual checks to find patterns without hiding data quality issues.",
            "objectives": "Filter or group a dataset\nCheck a result against the source data\nExplain one limitation in your analysis",
            "notes": (
                "Filter to the records that match your question, group by a meaningful category, "
                "and calculate a measure that has a clear definition. In Python, keep a reproducible "
                "notebook; in SQL, use readable SELECT, WHERE, and GROUP BY clauses.\n\n"
                "Check totals against the original data. Look for outliers, empty groups, and "
                "unexpected changes after cleaning. A chart should make a comparison easier, not "
                "make a weak result look certain.\n\n"
                "Try it: compare two groups, record the exact calculation, then explain one reason "
                "the comparison could be incomplete."
            ),
        },
        {
            "title": "Share an honest finding",
            "summary": "Turn a checked result into a short, clear explanation and next step.",
            "objectives": "Summarize a finding in plain language\nChoose a suitable table or chart\nSeparate evidence from recommendation",
            "notes": (
                "Lead with the question and the main result. Show the unit, time period, and "
                "population that the result describes. Label charts directly and include a source "
                "or calculation note so another person can verify the work.\n\n"
                "State what the data supports, what remains uncertain, and what additional "
                "information would help. Keep recommendations separate from observed facts.\n\n"
                "Try it: write a three-sentence summary containing one finding, one limitation, "
                "and one reasonable follow-up question."
            ),
        },
    ],
    "Design": [
        {
            "title": "Understand the people and task",
            "summary": "Ground a design decision in a real user, a context, and a task.",
            "objectives": "Describe a user goal without proposing a solution\nMap the key steps in a task\nIdentify one assumption to check",
            "notes": (
                "Begin with the person and the task they are trying to complete. Ask what they "
                "already know, what information they need, and where the current process causes "
                "hesitation or errors.\n\n"
                "A short journey map captures the steps, decisions, and questions a person meets. "
                "Label assumptions as assumptions; a quick conversation or usability observation "
                "can reveal what needs to change.\n\n"
                "Try it: describe one user, one goal, and three task steps without naming a screen "
                "or visual style."
            ),
        },
        {
            "title": "Sketch and prototype a flow",
            "summary": "Translate a user task into a clear structure before polishing the interface.",
            "objectives": "Arrange information by user priority\nSketch a complete task flow\nCreate a low-cost prototype",
            "notes": (
                "Make the next action obvious and keep related information together. Sketch the "
                "whole task, including its beginning, confirmation, and recovery when something "
                "goes wrong.\n\n"
                "A low-fidelity prototype is a learning tool, not a finished visual. Use it to "
                "check labels, order, and whether a person can predict what happens after an "
                "action. Keep accessibility and readable contrast in the first draft.\n\n"
                "Try it: sketch the main path and one recovery path for a task, then annotate what "
                "the user needs to know at each step."
            ),
        },
        {
            "title": "Test and refine the experience",
            "summary": "Use observation and feedback to improve a design without leading the user.",
            "objectives": "Write a neutral usability task\nObserve where a person hesitates\nChoose a change based on evidence",
            "notes": (
                "Give a participant a realistic task and let them decide what to do. Ask them to "
                "think aloud; avoid explaining the interface or suggesting the right button. Note "
                "hesitations, errors, and successful workarounds.\n\n"
                "Look for repeated patterns across observations. Prioritize a change that removes "
                "a real obstacle, then test the updated flow again. Record what changed and why.\n\n"
                "Try it: write one neutral test prompt and list the behaviors you would observe "
                "rather than the answers you hope to hear."
            ),
        },
    ],
    "Security": [
        {
            "title": "Think in assets and risks",
            "summary": "Recognize what needs protection and how common threats affect it.",
            "objectives": "Name an information asset and its owner\nExplain confidentiality, integrity, and availability\nDescribe a threat and its likely impact",
            "notes": (
                "Start with the asset: information, an account, a device, or a service. Ask who "
                "depends on it and what would happen if it were exposed, changed, or unavailable. "
                "These are confidentiality, integrity, and availability concerns.\n\n"
                "A threat is a possible cause of harm; a vulnerability is a weakness it could "
                "use; risk combines likelihood and impact. Keep examples within systems you own "
                "or have explicit permission to assess.\n\n"
                "Try it: write a simple asset, threat, weakness, and impact statement for a "
                "fictional school learning account."
            ),
        },
        {
            "title": "Build safer everyday habits",
            "summary": "Apply practical account, device, and data protection controls.",
            "objectives": "Explain why unique passwords and MFA help\nChoose a least-privilege permission\nDescribe a basic backup and update routine",
            "notes": (
                "Use unique passwords stored in a reputable password manager and turn on "
                "multi-factor authentication where available. Check sign-in prompts carefully "
                "and do not approve a request you did not initiate.\n\n"
                "Give people and services only the access they need, remove access when it is no "
                "longer needed, install trusted security updates, and keep backups that can be "
                "restored. Encrypt sensitive information in transit and at rest when practical.\n\n"
                "Try it: make a safe account-hardening checklist for your own learning account. "
                "Never share passwords or recovery codes."
            ),
        },
        {
            "title": "Respond and communicate clearly",
            "summary": "Practice a careful response plan for a suspected security incident.",
            "objectives": "Recognize a possible incident signal\nKnow how to report it safely\nDescribe why evidence and clear communication matter",
            "notes": (
                "If you suspect an incident, pause risky activity and report it through the "
                "organization's approved contact channel. Do not investigate systems you do not "
                "own or have permission to test.\n\n"
                "Capture the time, the account or device affected, what you noticed, and actions "
                "already taken. Avoid forwarding suspicious files or exposing private information. "
                "Follow the incident lead's instructions and use trusted devices to reset "
                "credentials if requested.\n\n"
                "Try it: write a short fictional incident report with the facts, impact, and "
                "immediate safe action clearly separated."
            ),
        },
    ],
}


def create_starter_lessons(apps, schema_editor):
    Course = apps.get_model("academy", "Course")
    Lesson = apps.get_model("academy", "Lesson")
    for course in Course.objects.all().iterator():
        lessons = LESSON_CONTENT.get(course.category)
        if not lessons:
            continue
        Lesson.objects.bulk_create(
            [
                Lesson(
                    course=course,
                    title=lesson["title"],
                    summary=lesson["summary"],
                    learning_objectives=lesson["objectives"],
                    lesson_notes=lesson["notes"],
                    video_embed_url=course.video_embed_url if order == 1 else "",
                    estimated_minutes=18 + order * 4,
                    order=order,
                )
                for order, lesson in enumerate(lessons, start=1)
            ]
        )


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("academy", "0002_course_video_embed_url"),
    ]

    operations = [
        migrations.AddField(
            model_name="enrollment",
            name="user",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="course_enrollments",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.CreateModel(
            name="Lesson",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160)),
                ("summary", models.CharField(max_length=280)),
                ("learning_objectives", models.TextField(help_text="Write one learning objective per line.")),
                ("lesson_notes", models.TextField(help_text="The lesson text and reference notes shown to learners.")),
                ("video_embed_url", models.URLField(blank=True, help_text="Optional HTTPS YouTube privacy-enhanced or Vimeo embed URL.")),
                ("estimated_minutes", models.PositiveSmallIntegerField(default=20)),
                ("order", models.PositiveSmallIntegerField(default=1)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("course", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="lessons", to="academy.course")),
            ],
            options={"ordering": ["order", "id"]},
        ),
        migrations.CreateModel(
            name="LessonProgress",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("is_completed", models.BooleanField(default=False)),
                ("personal_notes", models.TextField(blank=True, max_length=10000)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("lesson", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="progress_records", to="academy.lesson")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="lesson_progress", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-updated_at"]},
        ),
        migrations.AddConstraint(
            model_name="lesson",
            constraint=models.UniqueConstraint(fields=("course", "order"), name="unique_course_lesson_order"),
        ),
        migrations.AddConstraint(
            model_name="lessonprogress",
            constraint=models.UniqueConstraint(fields=("user", "lesson"), name="unique_user_lesson_progress"),
        ),
        migrations.RunPython(create_starter_lessons, migrations.RunPython.noop),
    ]
