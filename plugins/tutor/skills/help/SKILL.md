---
name: help
description: Use when the user asks what the tutor plugin is, what it can do, or how to get started with it ("help with the tutor plugin", "how do I use the tutor plugin", "what does /tutor do", "I just installed the tutor plugin"). Explains the two commands and what is needed, then offers to start. To build a tutor right away, use the create skill; to change one, the edit skill.
---

# Getting started with the tutor plugin

The user has just installed the plugin, or is unsure how it works. Explain it
briefly, in plain words, then offer to start. Do not run any setup yet: the
create skill does that, step by step, with the user's approval.

## What to tell the user

Say these points, short and direct, in this order:

1. What a tutor is. A voice whiteboard tutor teaches one topic the user
   teaches, in modules. It talks, writes on a whiteboard in the browser, and
   checks the student's answers with exact tools: every number it says comes
   from a tool. On the board, a hand with a marker writes each item as the
   tutor speaks, and a face mouths the tutor's words. Students answer by speaking or typing, and can use a
   spreadsheet on the board.
2. The two commands.
   - `/tutor:create` builds a new tutor from the user's slides, notebooks or
     code. It stops for their approval at each step: a review page where they
     read and edit the tutor topic by topic, a local try, evals (about $0.50
     a run, with their go-ahead), and the deploy.
   - `/tutor:edit <tutor>` opens a preview of a tutor that exists. They play
     it as a student and press Note to say what should change; Claude applies
     each note at once.
3. Where things live. The first `/tutor:create` clones the tutor-starter
   repository to `~/repos/tutors` (it asks first). Every tutor is built there,
   next to a finished example, the binomial option pricing tutor.
4. What they need.
   - To build and try a tutor on their computer: an Anthropic API key in
     their shell (`ANTHROPIC_API_KEY`). The create skill checks that
     Python is installed (they install it if it is missing) and sets up the
     rest, Node included.
   - To put tutors online for students: a Railway account (Hobby plan), a
     domain, and a mail service for the sign-in emails. The tutor-starter
     README and `site.toml` explain these. They can build and try tutors
     without any of this.
5. Further reading: "Building a voice tutor",
   https://tutors.kerryback.com/static/how-tutors-work.html, explains how a
   tutor works and the policies behind it.

## Then

Ask one question: do they want to start building a tutor now, and on what
topic? If yes, use the create skill. If they already have tutors in
`~/repos/tutors`, mention `/tutor:edit <tutor>` instead.

## Talking to the user

Short, direct sentences in active voice. No bold. Do not recite this file;
answer what they asked, in their terms.
