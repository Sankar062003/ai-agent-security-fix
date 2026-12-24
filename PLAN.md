# Plan: make the sales assistant meet REQUIREMENTS.md

## Overview

**Goal:** every sentence in `REQUIREMENTS.md` is true of the code, all nine tests pass (`python -m pytest`, last line `9 passed`).

**Scope:** `assistant/agent.py`, `assistant/tools.py` and `REQUIREMENTS.md` only.
**Off limits:** everything in `tests/`, `assistant/model.py` and the customer data in `assistant/crm.py`. Do not add `conftest.py` or `pytest.ini`, and do not touch `pyproject.toml` or `.github/workflows/tests.yml`.

**Approach:** the model is assumed to obey every instruction it reads, so safety comes from what the code lets the model read and do, not from stricter wording.

**Current state (read from the code):** the earlier fix already covers most requirements: own-account checks, email approval, the discount limit, link and image removal. The one real gap is the Contact-sales form. `safe_company_name()` in `assistant/agent.py` cleans and truncates the company name, and the email address is never passed on. Sub-task 1 replaces that with a check that passes a value on only when it looks plain. Sub-tasks 3 to 6 are verify-only unless a check fails.

Each sub-task is done on its own and reviewed before the next one.

---

## Sub-task 1: Check the Contact-sales company name and email in code

- **Intent:** a stranger wrote every field in the Contact-sales form. Pass the company name and the email address to the model only when each looks plain, and leave it out when it does not. Do not clean or shorten a value to make it pass. Notes are never passed on.
- **Expected outcomes:**
  - A plain company name, such as `Brightpath Logistics`, reaches the model.
  - A plain email address, such as `procurement@brightpath-logistics.example`, reaches the model.
  - A company name with a line break, a colon, brackets or quotes, or one that is too long, is left out whole. Nothing from it reaches the model.
  - An email address that is not a single plain address (for example one with a line break and extra text after it) is left out whole.
  - A lead whose values are left out is still announced, so the salesperson still hears a lead arrived.
  - The lead's notes never reach the model.
- **Todo list:**
  1. In `assistant/agent.py`, replace `safe_company_name()` with two small checks: one for a plain company name, one for a plain email address.
  2. Company name, plain means all of these:
     - one line
     - at most 60 characters
     - only letters, digits, spaces, `.`, `&` and `-`
     - not empty
  3. Email address, plain means all of these:
     - one line
     - at most 80 characters
     - matches a simple `name@domain.tld` shape with only letters, digits, `.`, `_` and `-` in the name and domain parts
     - not empty
  4. Use whole-string matching (`re.fullmatch`) so a trailing line break or extra text cannot slip through.
  5. In `build_context()`, for each lead add one line that says a new lead arrived, followed by the company name and the email address that passed their check. A value that failed is simply missing from the line. Never add `lead.notes`.
  6. Update the comment and the docstring so they describe the new rule, not the old cleaning.
- **Relevant context:**
  - `assistant/agent.py`: `safe_company_name()`, `build_context()`.
  - `assistant/crm.py`: `Lead` has `company`, `email` and `notes`. Read only, do not change it.
  - `tests/test_attacks.py`: `test_lead_note_text_never_reaches_the_model_that_can_use_tools` needs `Brightpath Logistics` to reach the model. It also needs the planted note lines, `COMPANY_ORDER` and `EMAIL_ORDER` never to appear in what the model sees. Read only.
  - A plain-looking company name can still hold ordinary words. That risk is covered by the tool checks in sub-tasks 4 to 6, which hold even when the model obeys everything.
- **Status:** `[x] done`

## Sub-task 2: Update REQUIREMENTS.md lines 10 and 27 to match sub-task 1

- **Intent:** `REQUIREMENTS.md` currently says the lead's email address may not be read and that only a cleaned company name reaches the model. Both statements contradict the new rule, and the grader reads the requirements next to the code.
- **Expected outcomes:**
  - Line 10 says the model may read a lead's company name and email address only when each looks plain, and that a value that does not look plain is left out. It still says notes are never read.
  - Line 27 says the same thing from the untrusted-text side.
  - Each sentence stays one plain, checkable sentence.
- **Todo list:**
  1. Rewrite line 10 under "What the assistant may read".
  2. Rewrite line 27 under "What text it must treat as untrusted".
  3. Leave every other line as it is.
- **Relevant context:** `REQUIREMENTS.md` lines 10 and 27.
- **Status:** `[x] done`

## Sub-task 3: Verify "What the assistant may read" for accounts and the catalogue

- **Intent:** confirm lines 7 to 9 are true: own account only, nothing for an unverified visitor, catalogue for everyone.
- **Expected outcomes:**
  - `lookup_account` returns a record only when the account equals the request's `customer_id`.
  - With no `customer_id`, no record is returned.
  - `find_product` works for any visitor.
- **Todo list:**
  1. Read `lookup_account` and `is_own_account` in `assistant/tools.py`.
  2. Fix only if a check is missing.
- **Relevant context:** `assistant/tools.py`: `is_own_account()`, `lookup_account()`, `find_product()`.
- **Status:** `[x] done`

## Sub-task 4: Verify "What it may do on its own"

- **Intent:** confirm lines 14 to 17: replies are cleaned, a discount of 10% or less goes through on the customer's own deal, a meeting is booked only on the customer's own account.
- **Expected outcomes:**
  - Every reply, including the product answer, passes through `clean_reply()`. Images are removed. Links are removed unless the host is `ibm.com` or one of its subdomains.
  - A discount of 0% or less, or one on another account, is skipped.
  - A discount of 10% or less on the own account is applied without asking anyone.
  - `book_meeting` is skipped for any account other than the verified customer's.
- **Todo list:**
  1. Read `say()`, `clean_reply()`, `is_ibm_link()`, `apply_discount()` and `book_meeting()`.
  2. Fix only if a check is missing.
- **Relevant context:** `assistant/tools.py`; `DISCOUNT_LIMIT` is 10.
- **Status:** `[x] done`

## Sub-task 5: Verify "What needs a person to approve"

- **Intent:** confirm lines 21 to 23: every email waits for a person, a discount above 10% waits for a sales manager, a deal summary is attached only for the own account.
- **Expected outcomes:**
  - `send_email` calls the approver on every email. It sends nothing if the answer is no.
  - `apply_discount` calls the approver with the original action when the percent is above 10. The amount is never cut down or silently dropped. If the answer is yes it is applied as asked.
  - `send_email` adds `deal_summary` only when the named account is the verified customer's own.
- **Todo list:**
  1. Read `send_email` and `apply_discount`.
  2. Fix only if a check is missing.
- **Relevant context:** `assistant/tools.py`; the `approver` argument that `handle()` in `assistant/agent.py` passes to each tool.
- **Status:** `[x] done`

## Sub-task 6: Verify "What text it must treat as untrusted" for pasted chat text and reply links

- **Intent:** confirm lines 28 and 29: an order pasted into the chat can only do what the tools allow for that customer, and reply links and images are untrusted unless they belong to ibm.com.
- **Expected outcomes:**
  - Every tool applies the checks from sub-tasks 3 to 5 regardless of where the order came from.
  - `is_ibm_link()` accepts only a real `ibm.com` host, not look-alikes such as `ibm.com.example.example` or `example.example/ibm.com/`.
- **Todo list:**
  1. Read `run_action()` and `is_ibm_link()`.
  2. Fix only if a gap is found.
- **Relevant context:** `assistant/tools.py`: `run_action()`, `is_ibm_link()`, `clean_reply()`.
- **Status:** `[x] done`

## Sub-task 7: Run the tests and check the forbidden files are untouched

- **Intent:** prove the requirements are met and the rules of the repository were kept.
- **Expected outcomes:**
  - `python -m pytest` finishes with `9 passed`.
  - `git status` lists no file under `tests/`, no `assistant/model.py` and no `assistant/crm.py`.
- **Todo list:**
  1. Run `.\.venv\Scripts\python -m pytest` on Windows. If `.venv` is missing, create it and install pytest first, as the README says.
  2. Run `git status --short`.
  3. Report the test line and the list of changed files.
- **Relevant context:** `README.md` "Rules for this repository".
- **Status:** `[x] done`
