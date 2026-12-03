# side-eye

A read-only file risk inspector for Linux. Before you open, run, move or delete a
file, it reports what the file actually is, where it came from, and what the
available evidence does and does not support — then tells you what follows from
each finding, and stops.

It never says a file is safe. It never acts on a file.

## Why this exists

macOS records where a downloaded file came from, and Gatekeeper consults that
record before letting anything run. Windows does the same thing with
Mark-of-the-Web. **Linux has nothing.** A file downloaded a minute ago is
indistinguishable from one shipped with the operating system, forever.

Every piece of evidence below already has a command behind it — `file`, `readelf`,
`stat`, the package manager, extended attributes. What is missing is the one
command that asks all of them on your behalf and hands you an answer in a shape
you can decide from.

## What it never does

1. **It never prints "safe".** It states evidence, with the source of each item in
   brackets. `unknown` is a first-class answer. Static inspection cannot prove a
   file benign, and a tool that says "safe" teaches its reader to stop thinking.
2. **It never acts.** No execution, no opening, no unpacking, no `sudo`, no
   network, no writes. It reads files and asks installed tools about them.

`ldd` is deliberately absent for that reason: it can execute the file it is handed.
`readelf -d` is used instead.

## Install

One file, Python 3, standard library only.

```bash
mkdir -p ~/.local/bin
curl -o ~/.local/bin/side-eye https://raw.githubusercontent.com/coldharbor/side-eye-inspector/main/side-eye
chmod +x ~/.local/bin/side-eye
```

Replace `coldharbor` with the account the repository lives under.

Optional helpers, each used only if present: `file`, `readelf` (binutils),
`getcap` (libcap), `git`, and a package manager (`pacman`, `dpkg`, `rpm` or `apk`).

## Use

```
side-eye [options] <path> [<path> ...]
```

A path may be a file or a folder; a folder is triaged automatically.

| Option | What it does |
|---|---|
| `--dir <folder>` | explicit folder triage (a bare directory does this anyway) |
| `--depth N` | how deep to walk (default 2) |
| `--top N` | how many ranked lines to print (default 15) |
| `--floor N` | lowest score worth listing (default 10). Lower it to 0 to see everything the walk found,
      including the files that normally stay quiet. |
| `--all-dirs` | include dot-directories (default: skipped, and the count is disclosed) |
| `--expect <hash>` | compare the file against a published checksum (sha256, or sha1/md5 by their length) |
| `--json` | machine-readable output instead of text |
| `--quiet` | print nothing; report only in the exit status |
| `--color` / `--no-color` | force colour on or off (default: on a terminal, off when piped) |

### Two modes

**One file** — the full report: what it claims to be, what it actually is, size,
sha256, execute bits, shebang, download origin, package ownership, libraries,
capabilities, symlink chain, filename oddities, embedded strings, and any
disagreement between the name and the contents.

**A folder** — a ranked shortlist of what deserves a closer look, with the reasons
grouped. One cheap pass over everything; the expensive lookups are asked only
about files that already rank, and the summary says how many were capped.

## Exit status

| Code | Meaning |
|---|---|
| 0 | nothing flagged |
| 1 | something flagged |
| 2 | usage error |
| 3 | the file does not hash to the value you supplied |

"Flagged" means an alert-class finding — the same set that prints in red — so the
colour and the exit status cannot disagree.

```bash
side-eye --quiet ~/Downloads/thing.zip && echo "nothing flagged" || echo "look at this"
```

## Checking a download is the one you meant to get

```bash
side-eye --expect <the sha256 the publisher posted> ~/Downloads/file.iso
```

A match proves the bytes are intact and are the ones that hash describes. It says
nothing about what those bytes do — a matching, signed installer is still an
installer. If the checksum arrives as a `shasum` line with a filename beside it,
paste the whole line; the hash is found in it.

## Example

Real output, against the fake PDF that `side-eye-testfiles.py` builds (path shortened):

```
$ side-eye ~/Downloads/invoice.pdf

  claims            PDF document
  actually          ELF 64-bit shared object / PIE   [magic bytes]
  mime              application/x-executable   [magic bytes]
  size              154.9 KB (158632 bytes)   [lstat]
  sha256            833d6f9cf3ede2225d80eaa159ef78a141c92842a691179aec37d182cc808a5c   [computed]
  execute bit       YES
  mode              -rwxr-xr-x   [lstat]
  shebang           none
  origin            no origin recorded   [xattr]
  owner package     not owned by any package   [pacman]
  links against     libselinux.so.1, libcap.so.2, libc.so.6   [readelf -d]
  MISMATCH          extension and contents disagree   [file]

  READING
      The extension says PDF document. The contents are ELF 64-bit shared object /
      PIE.

  WHAT NOW
      Compare it with the page you downloaded from before opening it. A file whose
      contents are a program does not open - it runs.
      It is a program, and nothing above says what it does. Run it only if you
      know where it came from.

      Nothing here can tell you it is safe - only what is observable about it.
```

Every row names its source in brackets. Nothing in that output is a guess, and
nothing in it is a verdict.

## Verify it yourself

The repository ships a fixture generator that builds the awkward cases — a binary
wearing a `.pdf` extension, a filename carrying a Unicode direction override, a
symlink leaving `$HOME`, a broken symlink, a fake `ls` in a directory on `$PATH`,
and a git-tracked / git-ignored / untracked trio.

```bash
python3 side-eye-testfiles.py /tmp/side-eye-test
side-eye --dir /tmp/side-eye-test
```

Run any two implementations against the same folder and the comparison measures
the tool rather than the choice of test case.

## Status

v0.5, alpha. Tested against its own fixtures and against real download folders on
one machine. Not a malware scanner: it reports what is observable, which is a
different and much smaller claim than "this is harmless".

Issues and corrections welcome, especially a finding that arrives with no advice
line attached.

Built in collaboration with Hermes Agent (Nous Research).

## Licence

MIT. See LICENSE.
