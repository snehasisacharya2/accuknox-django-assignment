# AccuKnox Django Trainee Assignment

A small Django project demonstrating signal dispatch and an iterable Python class. It uses SQLite and needs no external services.

## Run the assignment

Requires Python 3.10 or newer. From the folder containing `manage.py`:

```text
python -m venv .venv
```

Activate it with `source .venv/bin/activate` (macOS/Linux) or
`.venv\Scripts\Activate.ps1` (Windows PowerShell), then run:

```text
python -m pip install -r requirements.txt
python manage.py test --verbosity 2
```

The test runner creates and migrates its own temporary database. No server or separate migration command is needed to run the tests.

## Django signals

| Question | Answer | What the test demonstrates |
| --- | --- | --- |
| 1. Synchronous or asynchronous by default? | With ordinary `Signal.send()` and a synchronous receiver, dispatch is synchronous. | The receiver finishes before the line immediately after `send()` runs. The test checks the exact event order without sleeps. |
| 2. Same thread as the caller? | Yes for a synchronous receiver invoked by `send()`. | The test compares the caller and receiver thread IDs using `threading.get_ident()`. |
| 3. Same database transaction as the caller? | Yes when the receiver writes synchronously on the same database connection within the caller's active transaction. | Saving a `Sample` triggers a `post_save` receiver that writes an `AuditEntry` on the same alias. Both rows exist before rollback and disappear afterward. A committed control shows both writes can persist. |

All three demonstrations are in [assignment/tests.py](assignment/tests.py).
The transaction receiver is in [assignment/receivers.py](assignment/receivers.py).
`TransactionTestCase` is used for the transaction demo so the test runner does not wrap it in the outer atomic block that `TestCase` normally provides.

These results are scoped to synchronous dispatch. Django also supports async receivers and `Signal.asend()`; don't generalize the same-thread result to those cases. Signals do not start an outer database transaction for you. For work that should happen only after a successful commit, use `transaction.on_commit()` rather than assuming `post_save` means the transaction committed.

## Iterable Rectangle

[assignment/rectangle.py](assignment/rectangle.py) implements the Python iteration protocol with `__iter__`. For example:

```python
from assignment.rectangle import Rectangle

list(Rectangle(4, 2))
# [{'length': 4}, {'width': 2}]
```

Iteration yields length first, then width, with a separate dictionary for each.
Each call to `iter()` creates a fresh iterator.

References: [Django signals](https://docs.djangoproject.com/en/5.2/topics/signals/) · [Django transactions](https://docs.djangoproject.com/en/5.2/topics/db/transactions/).
