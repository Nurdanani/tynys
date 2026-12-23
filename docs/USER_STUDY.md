# Small user study: is the advice clear, useful and calm?

Aim: show with real people that the advice and the wellbeing section are understandable and not frightening.
Plan: 10-15 people (family, friends, classmates) and, if possible, one doctor and one psychologist. Mix of ages and of the three languages.

## How to run it (5 minutes per person)
1. Give the person a short task: "Open the page, choose the station near your home, fill in the form as yourself, press the button."
2. Ask them to read the advice and the "Take care of yourself" tab.
3. Ask the five questions below (1 = strongly disagree, 5 = strongly agree) and one open question.
4. Write the answers in `docs/user_study_template.csv` (copy it to `answers.csv`). Do not write names; use numbers.
5. Run `python tools/summarize_survey.py answers.csv --out docs/USER_STUDY_RESULTS.md` and put the table into the report.

## Questions
| Column | English | Русский |
|---|---|---|
| clear | The advice is clear | Советы понятны |
| useful | The advice is useful for me | Советы полезны для меня |
| not_scary | The tone is calm, not frightening | Тон спокойный, не пугающий |
| trust | I trust the advice | Я доверяю советам |
| would_use | I would use the service | Я бы пользовался(лась) сервисом |
| comment | What would you change? (open question) | Что бы вы изменили? (открытый вопрос) |

## What to write in the report
- Number of people, their roles and languages.
- The table of means and the share of answers 4-5 (the script writes it).
- Two or three quotes from the comments and what you changed because of them.
- Limits: small sample, not representative, answers about the page and not about health outcomes. Do not claim that the service improves health.
