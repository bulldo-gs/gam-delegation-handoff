# Review both directions of Gmail delegation

An employee leaves a service desk and later returns to a different role. Who can still open their old mailbox? Which other mailboxes still list them as a delegate? Those questions use opposite columns of the same GAM export.

[Read the Harbor sample](https://bulldo.gs/demos/mailbox-delegation/) · [Download the service-desk packet](https://bulldo.gs/downloads/gam-delegation-handoff.zip)

## Run the two sample cases

Download the packet, extract it, and run these commands from the extracted directory with Python 3.8 or later. On Windows, use `py` in place of `python3`. The script uses only the Python standard library and reads a local CSV. It never signs into Workspace.

```sh
python3 handoff.py examples/harbor.csv --client "Harbor service desk" --person sam@harbor.example --mailbox-domain harbor.example --output harbor.html
python3 handoff.py examples/ridge.csv --client "Ridge service desk" --person sam@ridge.example --mailbox-domain ridge.example --output ridge.html
```

Open each HTML file in a browser. Print it or save it as a PDF with your browser’s print command. The last three lines are for the client’s review owner to complete.

**Harbor.** The manager appears on Sam’s mailbox. Three different mailboxes list Sam as a delegate. One row says `pending` and another contains the deliberately unfamiliar `needs-review` fixture value. The report preserves each value for the reviewer. One further source row lacks a delegate.

**Ridge.** A coordinator appears on Sam’s mailbox. Nobody in this small export lists Sam as a delegate. A matching first name across clients has no bearing on the result. As a practice change, replace `shift@ridge.example` with `sam@ridge.example` in a copy of the Ridge CSV and rerun under a new output filename. The room mailbox should appear in the second section.

## Prepare a client handoff

1. Choose the client's **existing** GAM Gmail delegate export and record its snapshot time and which mailboxes it covered. Keep each client’s data in a separate directory. GAM writes the columns `User`, `delegateAddress` and `delegationStatus`; optional columns such as delegate names are ignored. [GAM’s delegate export documentation](https://github.com/GAM-team/GAM/wiki/Users-Gmail-Delegates#display-gmail-delegates)
2. Substitute the departing employee’s **primary** address, a client label and the client’s mailbox owner domain. If the same customer has several domains, repeat `--mailbox-domain` for each authorized domain. A mailbox owner outside your list stops the run before a report is written.
3. Review both sections and preserve the status text and source line. Repeated rows stay visible. The absence of a row can reflect partial export coverage. A mailbox or delegate listed under an alias, or a grant to a group, requires a separate authorized check.
4. Add the covered population, policy decision and responsible reviewer to the printed handoff. Save each client report privately. Keep real exports, addresses and reports out of public issues and repositories.

The school-district and university workflows that prompted this example are described in the [GAM operator discussion](https://groups.google.com/g/google-apps-manager/c/ltw1RB91dQU). A [second service-desk question](https://groups.google.com/g/google-apps-manager/c/sUNdn1a0fx0) illustrates why looking in one direction can miss an access relationship.
