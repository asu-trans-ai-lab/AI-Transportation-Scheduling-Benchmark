# Who keeps it, and how it stays safe

SchedulingNet is kept by the Transportation+AI Lab at Arizona State University. It follows the usual practice of secure open source: everybody may hand in, and every change is read and checked before it goes in.

- **Changes.** Only the keepers can change the main branch. Everybody else sends a pull request or fills in a form. The author of a change does not need any rights here.
- **Checks.** For every change a program grades all stored plans and counts all lower bounds again ([.github/workflows](.github/workflows)). It has the right to read, nothing else.
- **Plans from others are data.** The judge reads a plan as a table of numbers and never runs it. A program that somebody hands in is read by a person before it is run.
- **No secrets, no personal data.** There are no passwords, keys or names of travelers in the tables. All sources are public: [LICENSE-DATA.md](LICENSE-DATA.md).
- **Few parts.** The judge needs Python and nothing else. Solvers are only needed for new runs.
- **Traceable.** Every result carries its author, date, program and version. A wrong result is corrected in the open and stays in the history.

**Found a weakness?** Open an issue that says only that there is one, without details. A keeper will answer and agree on a way to send them.

Good places to read more: [OpenSSF best practices](https://www.bestpractices.dev/) and the [NSF program for secure open-source ecosystems](https://www.nsf.gov/funding/opportunities/pesose-pathways-enable-secure-open-source-ecosystems).
