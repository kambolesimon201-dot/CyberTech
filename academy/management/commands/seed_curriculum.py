from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from academy.curriculum import COURSE_CURRICULA, lesson_notes
from academy.models import Course, CourseModule, Lesson, QuizQuestion


QUESTION_TYPES = (
    (
        "SCENARIO",
        "In the situation described in this module, what is the best next step?",
        "action",
    ),
    (
        "PRINCIPLE",
        "Which principle should guide this work?",
        "principle",
    ),
    (
        "VERIFICATION",
        "What is the strongest evidence that the work succeeded?",
        "evidence",
    ),
    (
        "PROFESSIONAL PRACTICE",
        "Which professional practice is appropriate here?",
        "professional_rule",
    ),
)

COURSE_ART_IMAGES = {
    "Cloud Computing Basics": "images/courses/cloud-computing.jpg",
    "Data Analytics with Python": "images/courses/data-analytics.jpg",
    "Introduction to Artificial Intelligence": "images/courses/artificial-intelligence.webp",
    "Python for Everyone": "images/courses/python-development.jpg",
    "Cybersecurity Foundations": "images/courses/cybersecurity.jpg",
    "Web Development Fundamentals": "images/courses/web-development.jpg",
    "SQL & Database Design": "images/courses/sql-databases.png",
}
UNLISTED_COURSE_TITLES = {"Product Design Essentials"}


class Command(BaseCommand):
    help = "Seed complete, practical curricula and quizzes for all catalog courses."

    @transaction.atomic
    def handle(self, *args, **options):
        created_modules = 0
        updated_lessons = 0
        question_count = 0

        for course_title, curriculum in COURSE_CURRICULA.items():
            if course_title in UNLISTED_COURSE_TITLES:
                continue
            course = Course.objects.filter(title=course_title).first()
            if course is None:
                raise CommandError(
                    f"Course '{course_title}' is missing. Run migrations and load starter courses first."
                )

            art_image = COURSE_ART_IMAGES.get(course_title)
            if art_image and course.art_image != art_image:
                course.art_image = art_image
                course.save(update_fields=["art_image"])

            for module_index, content in enumerate(curriculum, start=1):
                module, module_created = CourseModule.objects.update_or_create(
                    course=course,
                    order=module_index,
                    defaults={
                        "title": content["title"],
                        "summary": content["summary"],
                        "learning_outcomes": content["outcomes"],
                        "project_brief": content["capstone"] or content["lab"],
                    },
                )
                created_modules += int(module_created)

                lesson, _ = Lesson.objects.update_or_create(
                    course=course,
                    order=module_index,
                    defaults={
                        "module": module,
                        "title": content["title"],
                        "summary": content["summary"],
                        "learning_objectives": content["outcomes"],
                        "lesson_notes": lesson_notes(content),
                        "estimated_minutes": 50,
                    },
                )
                updated_lessons += 1

                module_alternatives = [
                    curriculum[(module_index - 1 + offset) % len(curriculum)]
                    for offset in range(1, len(curriculum))
                ]
                for question_order, (kind, prompt, answer_key) in enumerate(
                    QUESTION_TYPES, start=1
                ):
                    correct_answer = content[answer_key]
                    distractors = []
                    for alternative in module_alternatives:
                        candidate = alternative[answer_key]
                        if candidate != correct_answer and candidate not in distractors:
                            distractors.append(candidate)
                        if len(distractors) == 3:
                            break
                    if len(distractors) < 3:
                        raise CommandError(
                            f"Not enough distinct quiz choices for '{course_title}', "
                            f"module {module_index}, question {question_order}."
                        )

                    correct_index = (module_index + question_order - 2) % 4
                    choices = list(distractors)
                    choices.insert(correct_index, correct_answer)
                    labels = ("A", "B", "C", "D")
                    QuizQuestion.objects.update_or_create(
                        lesson=lesson,
                        order=question_order,
                        defaults={
                            "prompt": f"{kind}: {prompt}",
                            "option_a": choices[0],
                            "option_b": choices[1],
                            "option_c": choices[2],
                            "option_d": choices[3],
                            "correct_answer": labels[correct_index],
                            "explanation": correct_answer,
                        },
                    )
                    question_count += 1

                QuizQuestion.objects.filter(lesson=lesson, order__gt=len(QUESTION_TYPES)).delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Curriculum ready: {created_modules} new modules, "
                f"{updated_lessons} lessons updated, {question_count} quiz questions."
            )
        )
