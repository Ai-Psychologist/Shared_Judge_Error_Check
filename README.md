# Shared Judge Error Check

[![Tests](https://github.com/Ai-Psychologist/Shared_Judge_Error_Check/actions/workflows/tests.yml/badge.svg)](https://github.com/Ai-Psychologist/Shared_Judge_Error_Check/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

This script estimates how much of an AI judge panel's error is shared by all the judges, and it shows why adding more judges cannot remove that part.

An AI judge is a language model that grades another model's replies. A common way to make the grades steadier is to ask several judges and average them. In the simulated demo here, going from 1 judge to 17 lowers the error from 0.207 to 0.143, and no number of similar judges would bring it below 0.139.

**Status:** version 0.1.0. So far the script has been run on simulated data only.

**Companion article:** This is the code that goes with my article [When AI Agents Agree, Are We Measuring Intelligence or Repetition?](https://realaipsychologist.substack.com/p/when-ai-agents-agree-are-we-measuring), published December 25, 2026. The article looks at a different preprint, "More Agents, More Echo". The method in this tool comes from the paper listed under Based on.

## ⚠️ Warning

Shared Judge Error Check has not been security audited or independently validated. It is research and demonstration code for testing the claims in the cited source. Do not use it in production, on sensitive or personal data, or as the sole basis for a safety, fairness or compliance decision.

This code is provided "as is", without warranty of any kind, as the MIT License states. You are free to take it, improve its security and features, and use it, but you are responsible for reviewing and testing your own version before you rely on it.

## Contents

- [Warning](#️-warning)
- [Why this matters](#why-this-matters)
- [Based on](#based-on)
- [Quick start](#quick-start)
- [What the demo shows](#what-the-demo-shows)
- [Use your own data](#use-your-own-data)
- [Scope and limits](#scope-and-limits)
- [Responsible use](#responsible-use)
- [Tests](#tests)
- [Repository layout](#repository-layout)
- [Citation](#citation)
- [Contributing](#contributing)
- [Author and license](#author-and-license)

## Why this matters

Five people who all studied from the same wrong answer key will agree with each other, and they will all be wrong. AI judges can do the same thing. If every judge misses the same warning sign in a chatbot reply, the panel looks confident and the miss stays hidden.

I believe an audit should say how much of its error is shared before anyone trusts the agreement. When the shared part is large, the money is better spent on people who read the missed items and check the wording of the criterion.

## Based on

Chao Li, Yingying Yu, Ruixia Sheng, Tao Wang and Bengu Wu, "Rubric-as-a-Variable: A Large-Scale Controlled Study of Rubric Design Properties and LLM-Judge Reliability", arXiv preprint 2612.22475, December 14, 2026. https://arxiv.org/abs/2612.22475

The study is a preprint. It compared nine AI judges with human annotators on criteria from 240 Chinese tasks. With the original criteria, it estimated that 37% of the judges' error was shared, once each judge's overall bias was set aside. The authors' code is at https://github.com/Chao1208/rubric-as-a-variable.

This script is a simplified version of the estimator in Section 4.4 of the paper, written separately from the authors' code. Three things differ:

- **Overall bias:** the paper first removes each judge's average bias. This script keeps it, so if all the judges are too lenient, that leniency counts as shared error.
- **The part that is not shared:** the paper separates a judge's own habits from the changes between repeated runs. This script reports them together.
- **Uncertainty:** the paper gives intervals around its estimates. This script gives a single number.

Use the authors' code if you need the full method.

## Quick start

Requirements: Python 3.10 or newer and numpy. There is no API key and no model to download.

```
# 1. Get the code
git clone https://github.com/Ai-Psychologist/Shared_Judge_Error_Check.git
cd Shared_Judge_Error_Check

# 2. Install numpy
python3 -m pip install -r requirements.txt

# 3. Run the demo on simulated data
python3 shared_judge_error_check.py
```

## What the demo shows

The demo simulates 300 items, 5 human votes per item and 4 judges. On about 15% of the items, all the judges are made to give the same verdict, and on the clear items that verdict is wrong. This is what it prints:

```
DEMO DATA: simulated votes, not results from any real model
Error of a single judge: 0.207
Shared error (the floor): 0.139
Part of the error that is shared: 67%

Judges on the panel   Expected error
                  1            0.207
                  3            0.161
                  5            0.152
                  9            0.146
                 17            0.143
```

Error here means the average squared gap between a verdict (1 for pass, 0 for fail) and the share of people who would pass the item. A judge that always matches a unanimous group scores 0. The script also subtracts the noise that comes from asking only five people.

Going from one judge to three removes two thirds of the error that a bigger panel can fix. After that, each new judge costs the same and fixes less, because the 0.139 they all share stays where it is.

These numbers come from one simulated data set. Across 1,000 repeats of the simulation, the shared error averaged 0.125, close to the 0.126 built into the design. In 95% of those repeats it landed between 0.088 and 0.162, so treat an estimate from 300 items as a rough one.

## Use your own data

Put your verdicts in two tables of 1 (pass) and 0 (fail), with one row per item in the same order. The first has a column for each judge, and the second has a column for each human vote. You need at least two of each, and no gaps.

```python
from shared_judge_error_check import panel_error, shared_error

judges = [[1, 1, 0], [0, 0, 0], [1, 1, 1]]
humans = [[1, 1, 1, 0, 1], [1, 1, 0, 1, 1], [1, 1, 1, 1, 1]]

shared, single = shared_error(judges, humans)
print(shared, single, panel_error(shared, single, 9))
```

Three items only show the format. A shared error at or below zero means that none was detected.

## Scope and limits

- **Averages only.** The floor applies to a panel that averages its verdicts. A panel that takes a majority vote follows a different curve, and the paper studies that separately.
- **Bigger panels are a prediction.** Any size above your own panel assumes that the new judges behave like the ones you have. A judge with different blind spots could lower the floor.
- **The human votes matter.** The estimate treats your reviewers as the reference. When the authors changed the group of annotators, their shared error estimate about doubled, so a high number can point to the people as well as the judges.
- **Contested items count.** If people split 50/50 on an item, any pass or fail verdict sits 0.5 away from them. When all the judges pick the same side, that gap is counted as shared error, even though nobody is clearly wrong.
- **It does not say why.** The script measures the size of the shared error. Finding the cause takes a person reading the items.

## Responsible use

Real verdicts and human votes can reveal who reviewed what and how a private rubric works. Remove names, keep your tables in `private_data/`, which the `.gitignore` keeps out of the repository, and do not put them in a public issue.

## Tests

```
python3 -m unittest discover -s tests
```

The ten tests need no model. They check the estimate against a case worked out by hand and against 300 simulated data sets where the right answer is known. Two more cases cover judges that share nothing and judges that share everything. The tests also compare the panel formula with every smaller panel inside the demo and with simulated panels of 17 judges. The rest check that unusable tables are refused and that this README shows exactly what the demo prints. GitHub runs them on every push, along with the demo.

## Repository layout

```
shared_judge_error_check.py             the script, each section labeled and explained
tests/test_shared_judge_error_check.py  unit tests
requirements.txt                        numpy, the only package needed
.github/workflows/tests.yml             runs the tests on GitHub
CHANGELOG.md                            release notes
CITATION.cff                            how to cite this tool
CONTRIBUTING.md                         how to report a problem or suggest a change
LICENSE                                 MIT License
```

## Citation

If you use this tool in research or a report, please cite it with the details in `CITATION.cff` (GitHub shows a "Cite this repository" button), and cite the Li et al. paper above for the method it simplifies.

## Contributing

Bug reports and suggestions are welcome. See `CONTRIBUTING.md`.

## Author and license

Sa'Vonye Martin | The Ai Psychologist | [aipsychologist.blog](https://aipsychologist.blog) | [LinkedIn](https://linkedin.com/in/aipsychologist)

MIT License. See `LICENSE`.
