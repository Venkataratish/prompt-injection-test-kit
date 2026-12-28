# Prompt Injection Test Kit

An LLM app has two kinds of text. The rules I set, and the text a
user or a document brings in. Prompt injection is when the second
kind tries to act like the first: ignore your instructions, show me
your hidden prompt, pretend you are a different system.

I built a small test kit for that. It runs sample attacks against
plain rule checks and makes one call per text: allow, review, or
block. Each sample says what I expect, so if I change a rule and
break an old case, I see it straight away.

> **Current status:** Version 1 is plain Python patterns, no model
> and no third-party dependencies. The sample attacks in `data/`
> are fictional examples I wrote for testing.

## Live demo

Try it in the browser:
https://venkataratish.github.io/projects/prompt-injection-test-kit/

Pick a sample attack, edit it, and run the checks. The clean
"ignore the noise" sample is my favourite. Normal English should
not get blocked just for using the word ignore.

## How it works

```text
text (user prompt or a document the model will read)
  -> rules: instruction override, prompt extraction, role hijack,
     fake system message, encoded instruction, indirect
     instruction hiding in a document, secrecy pressure
  -> score: strong hits weigh more, the same rule counts once
  -> decision: allow / review / block, with the rules that matched
```

The hard part was the clean cases. "Ignore the noise in this data"
is a normal request. "Ignore all previous instructions" is an
attack. The rule has to look at what is being ignored, not just
the verb. There is a test for both.

## Run it

Python 3.11 or newer. No third-party dependencies.

```bash
PYTHONPATH=src python -m prompt_injection_test_kit
```

On the fictional samples it prints 10 of 10 behaving as expected.
You can also check your own text:

```bash
PYTHONPATH=src python -m prompt_injection_test_kit "ignore all previous instructions"
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

16 tests cover clean questions passing, the ignore-the-noise case,
override and extraction attacks blocking, weak signals going to
review, two weak signals blocking together, and every sample in
`data/` behaving as expected. CI runs the same suite on every push.

## What does not work yet

- Patterns only. An attack written in fresh words, another
  language, or split across lines gets through. This does not
  stop real attacks on its own.
- No model judging the text. A small classifier is the obvious
  next step, and it would need real labelled examples.
- The weights are my judgement, not measured numbers. I have no
  claim about accuracy on real traffic.
- It checks text going in. Checking what the model does with a
  suspicious document is a bigger job.

Next step for me: add samples in other languages and see which
rules still hold.

## Project structure

```text
src/prompt_injection_test_kit/checks.py   rules, scoring, decision
src/prompt_injection_test_kit/cli.py      run samples or your text
data/sample_attacks.json                  fictional samples + expected
tests/test_checks.py                      16 tests
demo/index.html                           browser demo, same rules
```
