---
description: Write PROGRESS.html — in plain language, what has happened since the "As of" date of the current state. A hook asks for it before every commit.
argument-hint: ""
---

Write `PROGRESS.html` in the repo root: what has happened in this project since
the "As of" date of `project/global/state/core.md`, told in plain language for a
coauthor who has not followed the work.

Read `CLAUDE.md` if you have not already. Everything below assumes it.

There are two ways to arrive here. The user typed `/progress`, or a hook stopped
a `git commit` because the page was not current (`tools/progress_check.py`).
The work is the same. Only the last step differs.

`core.md` says where the project stands. This page says what has happened
since. When `/handover` folds the entries into `core.md` and moves the "As of"
date, the page starts again from that date.

## 1. Collect the records

1. Read the "As of" line at the top of `project/global/state/core.md`, and the
   headings of its research questions.
2. Read every entry dated after that date, your coauthors' as well as yours,
   and any entry of this session that is not committed yet:

   ```bash
   python3 -m tools.state show --kind entries --since <the day after "As of">
   ```

3. List the commits that no entry covers yet:

   ```bash
   python3 -m tools.chronology --gap --human
   ```

4. If the work you are about to commit deserves an entry and has none, write
   the entry first (`python3 -m tools.state new "what changed"`). The page tells
   what the entries record. It is not a second place to record things.

If the page exists and `python3 tools/progress_check.py --status` names only
the last commit, no entry has changed since the page was written. Then keep the
accounts, bring the lists of commits and the date in the first line up to date,
and save the page.

## 2. Group them

One section for each research question of `core.md` that has an entry since the
"As of" date, in the order of `core.md`. Work on the repository itself (tools,
records, the layout, the build) goes in a last section, "The repository and
other work". A research question with no entry gets no section; name it in the
closing line.

## 3. Write one account for each section

Write for an economist who has not followed the work this week and reads
neither the code nor the entries.

- Tell the story of the whole period since the "As of" date: what the issue
  was, what was done, what we learned, what is still open.
- Rewrite the account each time. Do not add a paragraph for each entry. If an
  earlier guess turned out wrong, tell what is known now.
- Say what a number means before you give it, and give only the numbers that
  carry the point. Compare with the paper or with the earlier result.
- State cautions plainly: what is a guess, what was fitted, what nobody has
  checked, what rests on one build of the data.
- Use no codes of ours (names of rounds, runs, decisions or labels), no
  symbols and no file names. Say the thing itself.
- Use whole sentences and everyday words, at most 350 words for a section. Use
  a small table only if it is clearer than a sentence.
- Report only what the entries and the commits record. Do not judge whether a
  result is good news, and do not recommend a next step.

The opening paragraph of each entry is written in plain language for this
purpose; start from those paragraphs and go to the detail of an entry when the
story needs it. Read the account once as that economist before you save it.

An example of the right level, from an invented project:

> We had not been able to reproduce the main table of the published paper: our
> estimate of the price effect was about half of theirs. The paper describes
> its sample in two places, and the two descriptions do not agree. We had
> followed the first.
>
> We now follow the second description, which keeps firms with less than two
> years of data, and reran every column. The main estimate is 0.31, against
> 0.33 in the paper. The other columns hardly moved.
>
> One caution: we chose between the two descriptions after seeing which one
> came closer, so the match is not independent evidence that this is the sample
> the authors used. Nobody has rebuilt the data a second time.
>
> Still open: the standard errors, which are a third larger than the paper's.

## 4. Add the technical records

Under each account, a collapsed list ("Technical records") of what the account
rests on:

- each entry: its title, linked to the entry's file by a relative path, then
  the date and the author;
- each commit with no entry yet that belongs to the section: short hash, date,
  author and subject. Put a commit you cannot place in the last section.

## 5. Write the page

One self-contained file, `PROGRESS.html`, in the repo root. Use this frame and
this style block exactly, so that the page looks the same whoever writes it:

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Progress</title>
<style>
:root{--bg:#fbfbf9;--ink:#22262b;--soft:#626a73;--rule:#dcdfe0;--card:#fff;--accent:#1d5f7a}
@media(prefers-color-scheme:dark){:root{--bg:#16191c;--ink:#e4e6e8;--soft:#9aa3ab;--rule:#31373c;--card:#1d2125;--accent:#7cc0da}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:940px;margin:0 auto;padding:40px 20px 80px}h1{font-size:28px;font-weight:600;margin:0 0 6px}h2{font-size:22px;font-weight:600;margin:0}
p{margin:8px 0}ul{margin:8px 0;padding-left:20px}li{margin:5px 0}
a{color:var(--accent)}.soft{color:var(--soft);font-size:14px}table{border-collapse:collapse;width:100%;margin:8px 0}th,td{text-align:left;vertical-align:top;padding:8px 14px 8px 0;border-bottom:1px solid var(--rule);font-size:15px}
th{font-size:13px;font-weight:500;color:var(--soft);vertical-align:bottom}section{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:24px 26px;margin-top:24px}
details{margin-top:18px}summary{cursor:pointer;color:var(--soft);font-size:14px}details li{font-size:14px}code{font-size:.9em;overflow-wrap:anywhere}
</style></head>
<body><main>
<h1>Progress</h1>
<p class="soft">What has happened since 17 December 2026, the date of the <a href="project/global/state/core.md">current state</a>. Written 18 December 2026.</p>

<section id="a-short-id">
<h2>The research question, as core.md names it</h2>
<p>The account, in paragraphs.</p>
<details><summary>Technical records</summary><ul>
<li><a href="project/global/state/entries/the-entry-file.md">Title of the entry</a>, 18 December 2026, author</li>
<li>Commit <code>abc1234</code> of 18 December 2026, author, no entry yet: subject of the commit</li>
</ul></details>
</section>

<p class="soft">No news on: the other research questions, by name.</p>
</main></body></html>
```

Rules for the page:

- The line under the title gives the "As of" date and today's date in words.
  If `python3 tools/promote.py --unconfirmed` lists files, or an entry since
  the "As of" date says a result rests on one build, add one sentence there
  that says so.
- If there is no entry after the "As of" date and no commit without an entry,
  the page has no section, and one paragraph says that nothing has happened
  since that date.
- No boldface in the accounts. Escape `&`, `<` and `>` in text.
- The page is in git. Add it to the commit you are making
  (`git add PROGRESS.html`), so that a coauthor gets it with a pull. The hook
  stops a commit that leaves it out.

## 6. Then

Check that the page is current:

```bash
python3 tools/progress_check.py --status
```

- If a hook sent you here: run `git add PROGRESS.html`, run the commit again,
  and do not open the page.
- If the user asked for the page: open it in the browser (`open PROGRESS.html`
  on a Mac), and tell the user in two or three sentences what it says. The
  changed page goes into your next commit; do not make a commit for it alone
  unless the user asks.

## If git reports a conflict in the page

Two people who commit at the same time both change the page, so a pull, a merge
or a rebase can stop on a conflict in `PROGRESS.html`. Do not merge the two
copies by hand: the page is written from the records, and the records merge
without conflict.

1. Resolve every other conflict first.
2. Take either copy of the page, to remove the conflict markers:
   `git checkout --theirs PROGRESS.html`.
3. Write the page again from step 1 above. It now reads both people's entries.
4. Run `git add PROGRESS.html`, then continue the merge or the rebase.
