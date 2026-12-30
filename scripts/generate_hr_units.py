"""Build the HR course for units 1-8 from hr_unit_questions.py."""
import json
import random

from generate_nlp_final import ROOT, html, write
from hr_unit_questions import BOOK_UNITS, EXTRA_ROWS

COURSE_ID = "ik_unite_1_8"
COURSE_NAME = "insan kaynakları 1. dönem final"
EXTRA_UNIT = 9
EXTRA_NAME = "50 Ekstra Soru · Ünite 1–8"


def question(number, text, options, correct, explanation, source):
    return dict(id=number, question=html(text), options=[html(o) for o in options],
                correct=correct, explanation=html(explanation), source=source)


def main():
    base = ROOT / COURSE_ID
    units = []
    for unit_id, name, pages, rows in BOOK_UNITS:
        units.append(dict(id=unit_id, name=f"{name} · s. {pages}"))
        write(base / f"unit{unit_id}.json", dict(unitId=unit_id, unitName=units[-1]["name"], questions=[
            question(n, text, options, "ABCDE".index(answer), explanation,
                     f"Ünite {unit_id} sonu, soru {n} · Konu: s. {page}")
            for n, (page, text, options, answer, explanation) in enumerate(rows, 1)]))

    # Every answer letter appears ten times, in a fixed shuffled order.
    positions = list(range(5)) * (len(EXTRA_ROWS) // 5)
    random.Random(184).shuffle(positions)
    extras = []
    for n, ((unit_id, page, text, answer, wrong, explanation), position) in enumerate(
            zip(EXTRA_ROWS, positions, strict=True), 1):
        options = wrong[:position] + [answer] + wrong[position:]
        extras.append(question(n, text, options, position, explanation,
                               f"Ekstra soru (yapay zekâ yazdı) · Ünite {unit_id}, s. {page}"))
    units.append(dict(id=EXTRA_UNIT, name=EXTRA_NAME))
    write(base / f"unit{EXTRA_UNIT}.json", dict(unitId=EXTRA_UNIT, unitName=EXTRA_NAME, questions=extras))

    write(base / "units.json", dict(courseId=COURSE_ID, courseName=COURSE_NAME, specialModes=[
        dict(id="mixed", name="🎲 Karışık Quiz", icon="🎲", description="Bütün bölümlerden rastgele 20 soru"),
        dict(id="all", name="📚 Tüm Sorular (130)", icon="📚", description="80 ünite sonu sorusu ve 50 ekstra soru"),
    ], units=units))

    # Replace the entry in place so the order of the home page does not change.
    entry = dict(id=COURSE_ID, name=COURSE_NAME, icon="👥", color="#be185d",
                 description="Kitap s. 1–184: 80 ünite sonu sorusu ve ayrı bölümde 50 ekstra soru, açıklamalı cevaplar")
    registry = json.loads((ROOT / "courses.json").read_text(encoding="utf-8"))
    ids = [course["id"] for course in registry["courses"]]
    if COURSE_ID in ids:
        registry["courses"][ids.index(COURSE_ID)] = entry
    else:
        registry["courses"].append(entry)
    write(ROOT / "courses.json", registry)


if __name__ == "__main__":
    main()
