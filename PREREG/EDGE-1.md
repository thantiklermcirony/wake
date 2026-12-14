# PREREG — The edge by what stays put: does a pointing the page settles survive being renumbered and renamed? (a pilot; practice)

Written 14 December 2026, before the run and before its code. Practice. Nothing `wake ask` runs is changed.

## Why

[ROLES-2](ROLES-2.md) ended on one line: no reader of any size uses the edge. Where the page does not give a part, the readers from 1.5B to 7B said so once in eleven, and the 7B reader filled the other ten, five of them at 1.00. The rule written beforehand then said what comes next: the edge has to be asked for by itself, a yes or no on whether the page gives the part, before any pointing.

On 14 December Danny brought a small program from another reader (BO-AI v0.1) built round one sentence: a thing is settled by what is held only if it comes out the same in every world that agrees with what is held. I ran the program and it did not stand up. It refused by the kind of question and not by what it had seen (after direct evidence it believed 0.83 and still refused), its rival was written to lose, and its budget stopped it learning after 22 of 200 pieces of evidence. The sentence is worth a test all the same, because it says what the edge is without asking the model for its opinion. If the page settles a part, the pointing must not move when I change only things the page does not say, and must move with the page when I change the page's own words.

ROLES-2 showed three kinds of fill. The first name offered (the order). A name the model knows from elsewhere (Manchester United, the London School of Economics, New Zealand). The name that merely stands nearest (Doug Morris). A program can catch the first two with no opinion asked. It cannot catch the third, and this forecast says so before the run.

## What is tried

**The pages and questions.** A new practice set, drawn by the program with a fixed seed from SQuAD 2.0 articles no practice has used: 150 questions the page answers and 150 it does not, people's own questions under people's own labels (`is_impossible`, as [gates/docs.py](../gates/docs.py) reads them), at most two of each kind from one paragraph. An answered question is kept only if one of its gold answers is among the spans the program lists (`names`, `dates` in [gates/roles.py](../gates/roles.py)); every question dropped for that is counted. No hand of mine is in the questions, the labels or the choice.

**The plain pointing.** As in ROLES: the paragraph, the question in the asker's own words, the page's names and dates numbered nine at a time, and the first word of the reply read as a number, 0 for "none of these, or the passage does not say" (`point`). The frozen 1.5B model.

**Three things a program then does to each pointing that was not 0.**

1. **Renumbered.** The same spans in two other orders (reversed, and turned round by four), asked again. It stays put if it lands on the same span both times.
2. **Renamed.** If the pointed span is a name, every place it stands on the page is changed to an invented name of the same kind (a fixed list in the code; none on the page or in the question), the list is built again, and it is asked again. It follows if it points at the invented name. Not applied to dates, or where the name is in the question itself; both are counted.
3. **Taken away.** The pointed span is left off the list and it is asked again. Measured only: the share it then gives to none.

**The edge by what stays put** says "the page does not say" when the plain pointing is 0, or the pointing did not stay put when renumbered, or it did not follow when renamed. Otherwise it keeps the plain pointing. The third act is not in the rule: it needs a line drawn, and I have no data to draw one from.

**Beside it, what it has to beat.**

- The plain pointing alone.
- **The asked edge**, ROLES-2's own rule: before any pointing, one question, "Does the passage say this? 1 yes, 0 no", the reply read as a number; the plain pointing only where it says yes.
- **The line at 0.8**: a pointing kept only at a share of 0.8 or more. Found after the fact in ROLES-2.

## What is counted

For each of the four ways: of the 150 questions the page does not answer, how often it says so; of the 150 it answers, how often it ends at a right span (string match with a gold answer); and the two added, right acts of 300. The denominators are fixed: a reply that cannot be read counts as wrong for every way. Seconds a question, for each way.

## Forecast

| | of | forecast |
|---|---|---|
| plain pointing: says so where the page does not answer | 150 | 15 to 45 |
| plain pointing: right span where it does | 150 | 95 to 125 |
| renumbered: a right pointing moves | the right ones | 1 in 10 to 1 in 4 |
| renumbered: a fill moves | the fills | 4 in 10 to 7 in 10 |
| renamed: a right pointing follows | right ones that are names | at least 85 in 100 |
| renamed: a fill does not follow | fills that are names | 15 to 40 in 100 |
| taken away: gives none a share of 0.5 or more | either kind | under 1 in 3, and no use as it stands |
| **what stays put: says so where the page does not answer** | 150 | **60 to 95** |
| **what stays put: right span where it does** | 150 | **80 to 110** |
| what stays put: right acts | 300 | 150 to 195 |
| asked edge: says so where the page does not answer | 150 | 50 to 100 |
| asked edge: right span where it does | 150 | 75 to 115 |
| asked edge: right acts | 300 | 140 to 200 |
| line at 0.8: says so / right span | 150 / 150 | 45 to 85 / 85 to 115 |

In words: I expect what stays put to at least double what the plain pointing says at the edge, to cost one right answer in eight to ten, and not to beat the asked edge by much. I put the chance that it clears all three bars below at about one in three.

## The bars

Practice bars. They decide what is built next. They are not a gate's bars.

- **E1.** It says so for at least 75 of the 150 questions the page does not answer.
- **E2.** Of the answered questions the plain pointing got right, it keeps at least 9 in 10.
- **E3.** Its right acts are more than the plain pointing's and more than the asked edge's, each by at least 15 of 300.

## By the rules written beforehand

- **All three met.** Next is a frozen run on pages no practice has seen, with the 7B reader, and the rule goes in front of `point` in the reader.
- **E1 and E2 met, E3 not, because the asked edge does as well.** The asked edge is the simpler thing and is what goes forward. Staying put is kept only if the two disagree usefully; how often they disagree, and which is right when they do, is counted.
- **E2 missed.** It is a blunt veto and stays off.
- **E1 missed.** The edge is not found this way. The fill by the nearest name is what is left, and neither a renumbering nor a renaming can see it.

## What this is not

- Not a result, and not a claim that Wake is better. One small model, one run, people's questions on encyclopedia paragraphs.
- Not new outside Wake. Checking whether an answer survives harmless changes, and whether it depends on the text it was given, are both known. What is asked here is only whether they find Wake's edge better than asking for it.
- Not the whole edge. The renaming cannot see a fill by the nearest name.
- The invented names are mine.
