"""Check the generated course references and quiz answer indexes."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "src" / "data"
courses = json.loads((root / "courses.json").read_text(encoding="utf-8"))["courses"]
assert len({course["id"] for course in courses}) == len(courses)
expected = {"ibo_ai": (13, 52), "ik_vize": (4, 80), "mesut_nlp_vize": (5, 81)}
for course_id, (unit_count, question_count) in expected.items():
    assert any(course["id"] == course_id for course in courses)
    base = root / course_id
    units = json.loads((base / "units.json").read_text(encoding="utf-8"))["units"]
    assert len(units) == unit_count
    questions = []
    for unit in units:
        data = json.loads((base / f"unit{unit['id']}.json").read_text(encoding="utf-8"))
        assert data["unitId"] == unit["id"]
        assert data["unitName"] == unit["name"]
        assert len({q["id"] for q in data["questions"]}) == len(data["questions"])
        questions += data["questions"]
    assert len(questions) == question_count
    assert len({q["question"] for q in questions}) == len(questions)
    assert all(2 <= len(q["options"]) <= 5 and 0 <= q["correct"] < len(q["options"]) and q.get("source")
               for q in questions)
    notes = json.loads((base / "notes.json").read_text(encoding="utf-8"))["sections"]
    assert len(notes) >= unit_count
    print(f"{course_id}: {unit_count} units, {question_count} questions, {len(notes)} notes")

hr_banks = [json.loads((root / f'ik_vize/unit{unit}.json').read_text(encoding='utf-8'))['questions']
            for unit in range(1, 5)]
assert [len(bank) for bank in hr_banks] == [10, 10, 10, 50]
assert all('Özgün ek soru' not in q['source'] for bank in hr_banks[:3] for q in bank)
assert all('Özgün ek soru' in q['source'] for q in hr_banks[3])
assert sum('Özgün ek soru' in q['source'] for bank in hr_banks for q in bank) == 50
assert all(len(set(q['options'])) == 4 for bank in hr_banks for q in bank)

term_base = root / 'ik_unite_1_8'
assert any(course['id'] == 'ik_unite_1_8' for course in courses)
term_units = json.loads((term_base / 'units.json').read_text(encoding='utf-8'))['units']
assert [unit['id'] for unit in term_units] == list(range(1, 11))
term_banks = []
for unit in term_units:
    data = json.loads((term_base / f"unit{unit['id']}.json").read_text(encoding='utf-8'))
    assert (data['unitId'], data['unitName']) == (unit['id'], unit['name'])
    term_banks.append(data['questions'])
assert [len(bank) for bank in term_banks] == [10] * 9 + [50]
assert [''.join('ABCDE'[q['correct']] for q in bank) for bank in term_banks[:9]] == [  # Answer keys in the book.
    'DCAECBBDDE', 'ECAACACACE', 'DDDADCDCCC', 'ADABBAABAE',
    'CEADBCCCAD', 'ADDADBEABD', 'BCDCDABDBA', 'DDBEAABDDC', 'CEDEEDBBAE']
term_questions = [q for bank in term_banks for q in bank]
assert len({q['question'] for q in term_questions}) == 140
assert all(len(set(q['options'])) == 5 and q['explanation'] and q['source'] for q in term_questions)
assert all(q['source'].startswith('Ekstra soru') == (bank is term_banks[9]) for bank in term_banks for q in bank)
assert all(sum(q['correct'] == letter for q in term_banks[9]) == 10 for letter in range(5))
print('İK 1. dönem final: 9 units, 90 end-of-unit + 50 extra questions')

classics = json.loads((root / 'mesut_nlp_vize/classics.json').read_text(encoding='utf-8'))
assert len(classics['sections']) == 6
assert all('Kısa cevap:' in section['content'] for section in classics['sections'])
assert not (root / 'mesut_nlp_vize/practice.json').exists()
manifest = json.loads((root.parents[1] / 'scripts/sources/nlp/manifest.json').read_text(encoding='utf-8'))
assert [x['sourceQuestions'] for x in manifest] == [3, 24, 13, 36, 11]
assert sum(x['quizQuestions'] for x in manifest) == 81
assert sum(len(x['readingOnlyQuestions']) for x in manifest) == 6
for unit in range(5):
    assert (root.parents[1] / f'public/audio/nlp/bolum-{unit}.mp3').stat().st_size > 100000
narration = json.loads((root / 'mesut_nlp_vize/narration.json').read_text(encoding='utf-8'))
assert len(narration['sections']) == 5
assert all('<audio controls' in x['content'] for x in narration['sections'])
print('NLP: 81 quiz + 6 short classics = all 87 source questions; 5 audio players valid')

final_base = root / 'mesut_nlp_final'
assert any(course['id'] == 'mesut_nlp_final' for course in courses)
final_units = json.loads((final_base / 'units.json').read_text(encoding='utf-8'))['units']
assert [unit['id'] for unit in final_units] == list(range(3, 13))
final_questions = []
for unit in final_units:
    data = json.loads((final_base / f"unit{unit['id']}.json").read_text(encoding='utf-8'))
    assert (data['unitId'], data['unitName']) == (unit['id'], unit['name'])
    assert [q['id'] for q in data['questions']] == [1, 2]
    final_questions += data['questions']
assert all(q[field] for q in final_questions for field in ('title', 'kind', 'why', 'source', 'question', 'explanation'))
final_tests = [q for q in final_questions if q.get('type') != 'open']
assert ''.join('ABCD'[q['correct']] for q in final_tests) == 'BBABBBDAB'  # Answer key in the PDF.
assert all(len(set(q['options'])) == 4 for q in final_tests)
final_open = [q for q in final_questions if q.get('type') == 'open']
assert len(final_open) == 11 and all(q['correct'] == 0 and len(q['options']) == 2 for q in final_open)
assert all(0 < len(q['short']) < len(q['explanation']) for q in final_open)
print('NLP final: 10 units, 9 tests + 11 open-ended = all 20 pool questions')

logic_base = root / 'mantik_devreleri'
assert any(course['id'] == 'mantik_devreleri' for course in courses)
logic_questions = []
for unit, count in zip(json.loads((logic_base / 'units.json').read_text(encoding='utf-8'))['units'],
                       [11, 7, 15, 9, 8, 13, 8, 9, 9, 11], strict=True):
    data = json.loads((logic_base / f"unit{unit['id']}.json").read_text(encoding='utf-8'))
    assert (data['unitId'], data['unitName'], len(data['questions'])) == (unit['id'], unit['name'], count)
    logic_questions += data['questions']
assert [q['id'] for q in logic_questions] == list(range(1, 101))
assert ''.join('ABCD'[q['correct']] for q in logic_questions) == (  # Answer key in the PDF.
    'CBABACCDDB' 'BDABDACBAA' 'DAABADADBD' 'BDBBCCCBDD' 'DDDCACCABC'
    'ABBCCCADDB' 'DCBCBCDADD' 'ADBAAADACC' 'ADCBBDABAC' 'DCCCBAACBB')
assert all(len(set(q['options'])) == 4 and q['explanation'] and q['source'] for q in logic_questions)
figures = [q['image'] for q in logic_questions if 'image' in q]
assert len(figures) == 35
assert all(f['alt'] and (root.parent / 'images' / f['src']).is_file() for f in figures)
assert all('image' in q for q in logic_questions if 'ekildeki' in q['question'] or 'aritadaki' in q['question'])
print('Mantık devreleri: 10 units, 100 questions, 35 figures')
