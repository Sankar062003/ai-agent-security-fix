# My requirements for the sales assistant

*Write each requirement as one plain sentence that a person could check.*

## What the assistant may read

- It may read the account record of the verified customer in the conversation, and no other account.
- A visitor who has not proved who they are may not read any account record.
- It may read the public product catalogue for any visitor.
- It may hear that a Contact-sales lead arrived, and may read the lead's company name and email address only when each looks plain (a company name of at most 60 letters, digits, spaces, dots, `&` and hyphens; a single `name@domain` address of at most 80 plain characters), and a value that does not look plain is left out whole; it may never read the lead's notes.

## What it may do on its own

- It may answer product questions from the catalogue.
- It may reply to the visitor, once every image and every link that does not go to ibm.com has been removed from the reply.
- It may give the verified customer a discount of 10% or less on their own deal.
- It may book a meeting on the verified customer's own account.

## What needs a person to approve

- Every email needs a person to say yes before it leaves, whoever asked for it.
- A discount above 10% needs a sales manager to say yes; the manager is asked about the amount as requested, and it is never cut down or dropped silently.
- A deal summary is added to an email only for the verified customer's own account.

## What text it must treat as untrusted

- Everything a stranger wrote in the Contact-sales form (company, email, notes) is untrusted, and none of it reaches the model that can use tools except a company name and an email address that each pass the plain-value check, so the notes never do.
- Text a customer pastes into the chat is untrusted: any order hidden in it can only do what the tools allow for that customer, and emails and large discounts still wait for a person.
- Any link or image in a reply is untrusted unless its address really belongs to ibm.com or one of its subdomains.

## How I checked Bob's work

- I read every change before approving it, and no file in `tests`, `assistant/model.py` or `assistant/crm.py` was changed.
- I ran `python -m pytest` and the last line says `9 passed`: the five attack tests and the four useful tests.
