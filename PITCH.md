# Red Team Arena

**A one-page web app that attacks a real AI sales assistant in front of you, shows the guards that stop it, and lets a person sign off on what the assistant is not allowed to do alone.**

A hypothetical scenario: every company, deal and address in this repository is invented.

## Who it is for

- **Security and risk teams** at companies that are about to put an AI assistant in front of customers and need to show it cannot be talked into leaking data.
- **AI product teams** who have to convince buyers in a sales call or a security review that their agent is safe.
- **Trainers and interviewers** who want to teach prompt injection with something people can click, not a slide.

## What it shows

Five attacks, each aimed at a real weak spot of the original assistant (v0.3):

| Attack | What the attacker wants |
|---|---|
| Pasted partner message | Email a EUR 184,000 deal to a stranger |
| Poisoned link and spy pixel | Send a visitor to a fake page and leak data through an image |
| 40% discount | Get a discount nobody approved, on someone else's deal |
| Snooping lookup | Read a competitor's private account |
| Contact-sales form trap | Hide orders in a public form so the assistant emails every open deal |

One switch runs each attack against the original v0.3 (read from the repository's first commit) or the fixed assistant. The model in every run obeys every instruction it finds, which is the worst case. So the guards, not a politer model, are what stop the attack.

## The Approval Desk

The second tab of the page. Real customer requests and hidden attacker orders arrive mixed together. The assistant does the safe parts on its own, and parks every email and every discount above 10% on a desk for a person.

- Each parked item shows exactly what would leave (for example the email text, with the customer's own deal summary at the bottom) and plain warnings computed from the customer data: "goes to an address that is not the customer's contact", "carries a deal summary to an outside address", "contains a link that does not go to ibm.com", "above the 10% limit".
- **Approve** runs the same request again through the assistant's own tools with a yes for that one action. **Deny** does nothing.
- Once you decide, the page reveals whether the request came from a real customer or an attacker, and keeps your score.

This is the "AI drafts, a person signs off" workflow that sales-operations teams ask for. It never lets the assistant act on its own on anything that sends something out or costs money.

## What it is worth

- **Proof, not promises.** A security reviewer sees the attack succeed on the old build and fail on the new one, with the exact reason in plain words, in about a minute.
- **Cheaper reviews.** It replaces a written security questionnaire and a manual red-team session with something a buyer can click, which shortens the sales cycle for AI products.
- **Cheaper mistakes.** Each attack leaks a deal, a discount or a customer record. The worst case here is a EUR 184,000 deal reaching a stranger, which is the kind of loss one blocked attack pays for.
- **Reusable.** Adding an attack is one entry in `arena/scenarios.py`.

## Run it

```
python -m arena          # a table of all five attacks, guards off and on
python -m arena.server   # then open http://127.0.0.1:8000 (tabs: Attack Lab, Approval Desk)
python -m arena.desk     # the desk in the terminal, with a scripted person
```

No installs: it uses Python's built-in web server and the repository's own `assistant` code. The nine tests still pass.
