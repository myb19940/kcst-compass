# Official KCST sources received

The owner uploaded these documents on 2026-12-17. They are treated as data. Only what they state is recorded as
CONFIRMED; anything inferred is labelled as such and stays OPEN until KCST confirms it.

## 1. General Guidelines for Degree Courses (Fall 2023/2024), 3 pages
Faculty-facing guidelines for one semester, so some rules may have changed since (see the conflicts section below).
- Fall 2023/24 ran from 10 Sep 2023 to 18 Jan 2024. Final exam week was 3–10 Jan 2024 and make-up finals were on 16–17 Jan 2024.
- Classes and labs are on campus. Faculty use the approved course outline, which is explained in the first lecture.
- **Grade distribution is fixed per course category** (→ knowledge/academic-rules/assessment-structure.md):
  - Without lab: in-class assessment (homework, quizzes) 40%, midterm 20%, final 40%.
  - With lab: in-class 15%, lab activities (reports, lab exam) 25%, midterm 20%, final 40%.
  - Variations need justification and approval from the HoD and the Dean.
- Multi-section courses may hold common quizzes on Saturdays.
- *No make-up exams for midterms.* For an eligible absent student, the midterm counts as 50% of the final exam.
- Instructors enter attendance in the **SIS**, which uses it when calculating final grades.

## 2. Academic Calendar 2025-26, 7 pages
→ knowledge/university/academic-calendar-2025-26.md
- The year has two regular semesters of about 15–16 weeks and a summer term of about 8 weeks. Each semester has two study periods, each followed by exams.
- Opening hours are 8 am–8 pm and office hours are 8 am–3 pm. Teaching days are Sunday–Thursday; midterms start on Saturdays.
- A **W grade** exists: "course drop & postpone the semester (grade W)". It has separate deadlines for PUC-sponsored students and for self-funded and other students.
- The calendar also shows make-up midterm exams, grade appeals for final exams, early registration, changing program, transfer-credit request deadlines, graduation document deadlines, and a statement that "exams transfer to the day after the last day" if a public holiday falls on an exam day.

## 3. Study-plan page (registration "home"), 2 pages
→ knowledge/degree-plans/ece-plan-v_all.yaml
- Document AR/14, version 01, dated 01/08/2023, status Active. It is the plan for major **EC** (Electronics and Communications Engineering), plan "v_all".
- It gives every course's credits, prerequisites (including OR alternatives) and co-requisites, and the requirement groups with their credit totals.
- **Foundation courses carry 0 credits.**
- The page also had a student's personal fields and progress. Those were ignored and not stored.

## 4. Timetable, Spring 2026-27, 29 pages (printed 18/12/2026)
→ knowledge/course-catalog/timetable-spring-2026-27.csv
- Spring 2026-27 runs from 31/01/2027 to 03/06/2027. All sections are "In-Campus".
- The CSV has 852 weekly meetings: 427 lecture and lab sections across 77 courses. Each meeting has the course, component, section, day, start and end time, room, instructor, and three seat numbers.
- Lab sections use the course code with an "-H" suffix and their own section numbers.
- Extraction: I parsed the PDF text by column position and checked page 1 against the rendered page. There were 0 unparsed cells and 0 duplicate meetings.
- Not extracted:
  - The per-row "(x,y,z)" figures. Their meaning is unknown and my parser could not reliably tie them to the right course.
  - The printer's user ID from the page footer.

## Conflicts and open points found in the sources
- **Make-up midterms.** The 2023/24 guidelines say there are none; the 2025-26 calendar lists make-up midterm dates. The newer document wins provisionally. Confirm with KCST.
- **Assessment weights** come from 2023/24 guidelines. Confirm they still apply.
