# CHANGELOG

> History of kiro-iso-builder — newest first.

---

## 2027.01.02

### What Changed
- **The password window of the build speaks your language.** Its sentence was always in English, also in a translated app.

### Technical Details
- The text in `run_in_pty()` was not wrapped in `_()`. One new text, translated in all 13 languages.
- Tested in QEMU in Dutch and Japanese, with the real window and a stand-in for the sudo question.

### Files Modified
- `functions.py`, `po/`, `locale/`, `CHANGELOG.md`

## 2026.12.31

### What Changed
- **A leaner ISO in one click.** New choice at the top of Configure: Optional packages, with Keep my selection, Everything and Lean.
  Lean keeps the desktop, Firefox, VLC, printing, Bluetooth and the basic tools and leaves 63 of the 121 optional packages out: an
  estimated 1.9 GB less on a Cinnamon or XFCE ISO. Every package can still be changed on the next page. Reason: a reviewer on YouTube
  unticked 47 packages by hand, which took him 6 minutes and saved 1.7 GB.
- **The desktop goes first during a build.** The build now only takes the CPU time that nothing else wants. The final compression uses every core,
  whatever "Keep 2 cores free" in ATT says, and made the reviewer's PC sluggish.
- **Lean keeps the Japanese font for chadwm and ohmychadwm.** Their bars can show Japanese numbers as tags. The other editions leave
  it out, as before.

### Technical Details
- `LEAN_KEEP_EDITION` in `functions.py` holds what Lean keeps per edition; `lean_excludes()` now takes the ticked editions.
- `LEAN_KEEP` in `functions.py` lists what stays, so a new optional package is left out of Lean until it is added there. An edition's
  own extras stay. The choice is applied on Save & Continue and jumps back to Keep my selection, so saving again keeps later changes.
- `low_priority()` starts the build with `chrt --idle 0` (SCHED_IDLE). The first version today (26.12-03) used `nice`, and a real ISO
  build showed that it did nothing on Kiro: ananicy-cpp sets bash back to -4 and the whole build inherits that. It leaves the policy
  alone, and sudo passes it on. Measured on two busy cores: the slowest 1 % of a desktop job took 16 ms instead of 22, against 15 with
  no compression running.
- Four unit tests. Five new texts, translated in all 13 languages.

### Files Modified
- `functions.py`, `configure_gui.py`, `build_gui.py`, `tests/test_functions.py`, `README.md`, `po/`, `locale/`, `CHANGELOG.md`

## 2026.12.28

### What Changed
- **The folder you pick on Pre-flight is now the folder KIB uses** (Erik, on riker). Picking a new, empty folder was saved, but when an
  older clone existed in `~/kiro-iso-next` KIB silently kept using that one: the page showed the old path with green checks and the ISO would
  have been built next to the old clone. Now KIB only looks in the picked folder and offers to clone there. The page shows the picked
  folder itself, without `/kiro-iso-next` behind it, and a second line says where the clone will go when there is none yet.
- **New button on the Done screen: Open in Virtual Machine Tweak Tool** (Erik). It opens the ISO that was just built in Virtual Machine
  Tweak Tool Premium, where the machine stays, gets its own settings and can install itself. The button only shows when that app is
  installed; Test in QEMU and Test in VirtualBox stay as they are.

### Technical Details
- `find_build_scripts()` only tries the home and `/usr/share` clones when no folder was picked. `_update_repo_label()` shows
  `build_base_dir()`; Browse opens there too. No new texts to translate. Two unit tests; the one for this case fails on the old code.
- Starts `virtual-machine-tweak-tool-premium --install <iso>` (from 26.12-16; an older version just opens). Pressed for real on a virtual
  screen, with the other app closed and with it open already. Translated in all 13 languages.

### Files Modified
- `functions.py`, `preflight_gui.py`, `tests/test_functions.py`, `README.md`, `done_gui.py`, `po/`, `locale/`, `CHANGELOG.md`

## 2026.11.27

### What Changed
- **Screenshots in the README** (Erik): a Screenshots section with the eight screens (Pre-flight, Configure twice,
  Packages, Add apps, the build summary, Build, Done), taken on picard building the standard ISO. The images live in
  `images/`, which the PKGBUILD does not install. The same set replaces the June screenshots on kiroproject.be.
- **The size estimate follows the NVIDIA driver choice** (Erik's minimal-ISO test on picard). KIB counted the
  open driver set that `packages.x86_64` lists whatever `nvidia_driver` said, so a build with NVIDIA set to none
  still counted nvidia-utils (1 013 MiB installed) and nvidia-open-dkms: the minimal ISO (ohmychadwm only, one
  kernel, NVIDIA none, 0/111 optional packages) estimated 3.89 GB and came out 3.44 GB (+12.9 %). Now 3.46 GB
  estimated against 3.44 real (+0.4 %). The build summary's package lists follow the choice too.
- **The size estimate is refitted on Kiro's own builds** (Erik: "we need to adjust the calculation on the basis of
  kiro and our own builds"). For the standard Kiro ISO it said "about 7.0 GB" while the real v26.12.01 ISO is
  6.86 GB (+1.85 %): the model was fitted mostly on October builds made with zstd level 3, and Kiro builds at level 6
  since 2026-11-15. Each booting kernel now counts 484 MiB (was 530; measured 479 and 489 MiB on the two level-6
  builds with logs) and the squashfs base 415 MiB (was 444), set so KIB's own estimate of the standard ISO lands on
  its real size: 6 857 909 474 bytes estimated against 6 858 184 704, now shown as 6.9 GB.
- **The ISO size is estimated before the build.** In his November KIB review Jacinth Samuel unticked packages
  expecting a much smaller ISO, and only got about 900 MB off a 6 GB image; KIB told him nothing until mkarchiso was
  done. The Packages page now says "Estimated ISO size: about 6.8 GB (0.9 GB less than with every package ticked)"
  under the list and updates with every tick, the Build page shows the same line, and the build summary page has an
  "Estimated ISO size" tile.

### Technical Details
- `_with_selected_nvidia()` mirrors `build-the-iso.sh` `inject_nvidia_packages()`: every `nvidia-open-dkms`,
  `nvidia-utils`, `nvidia-settings`, `nvidia-580/470/390xx*` and `libva-nvidia-driver` name goes, then the chosen
  driver's set is added (none adds nothing, 390xx has no libva). An unknown driver value leaves the list as is.
  `_shipped_names()` returns through it. Two new tests.
- Model: `0.365 × installed size + 444 MiB` for airootfs.sfs (zstd -6, 1M blocks), plus ~530 MiB per booting
  kernel (the live kernel and the fallback entry's: vmlinuz + initramfs in /arch/boot and the EFI image). Fitted on
  the six builds in `~/.config/kiro-iso-builder/logs` (2026-10-18 to 2026-11-23, 3.8 to 6.5 GB), whose build.log
  holds pacstrap's "Total Installed Size", mksquashfs's "Filesystem size" and xorriso's sector count. On pacstrap's
  numbers it is within 4 % of every real ISO; through KIB's own dependency resolution the 11-23, 10-20 and 10-21
  selections came out 0.6 %, 2 % and 3 % low (calamares and the kiro-calamares-* packages are not in a normal
  host's sync db).
- `_sync_db()` records `Installed Size` into a separate `_SIZES` dict in the same `pacman -Si` pass; the
  `(depends, provides)` tuples are unchanged. `_installed_bytes` strips a `repo/` prefix (`cachyos/pahole`).
- `iso_size_estimate(excludes, editions)` returns the estimate and the same with nothing excluded, so the page can
  name the saving. Warm it costs ~12 ms on the real db, the same as the existing "still ships" check per tick.
  `iso_size_text()` drops the saving when it is under 0.05 GB. Decimal GB, as on the Done screen.
- 3 new strings, translated in all 13 catalogs (merged with `msgmerge --compendium`; 0 fuzzy, 0 untranslated).
- Tests: four unit tests (an exclude removes its size, a second kernel adds the per-kernel overhead, repo-prefixed
  names get a size, the saving only shows when there is one); `gui_smoke.py` fails unless the Packages status and
  the Build page carry the estimate. Run on GTK4 Broadway.

### Files Modified
- `functions.py`, `packages_gui.py`, `build_gui.py`, `tests/fixture.py`, `tests/test_functions.py`,
  `tests/gui_smoke.py`, `po/*.po`, `po/kiro-iso-builder.pot`, `locale/*/LC_MESSAGES/kiro-iso-builder.mo`,
  `README.md`, `CHANGELOG.md`

---

## 2026.11.24

### What Changed
- **Searching for a package that always ships now names it.** In his November KIB review, Jacinth Samuel looked
  for archlinux-logout, betterlockscreen and ATT, found nothing, and concluded he would have to "edit the package
  list". They are core packages, listed only inside the folded "always ships" list among about 300 names. A note
  under the search box now says "Always ships, so not in the list below: …" for any core, edition-fixed or
  dependency package that matches.
- **One sudo password per build** comes from kiro-iso-next's new sudo keepalive in `build-the-iso.sh`, so the Build
  screen's "asked for your password once" is now true. No KIB code change was needed for it.
- **The build-script contract test works again.** `check_group_drift` has queried through `qpacman` since 2026-11-15,
  and the test stubbed only `pacman`.

### Technical Details
- `_update_search_note` runs at the end of `_apply_filter`, so it follows both typing and the background
  always-ship scan (`_on_kept_ready`). It matches `_core` ∪ `_hidden` ∪ the edition-fixed packages, starts at two
  characters, and shows at most 8 names. New string translated in all 13 catalogs.
- `tests/gui_smoke.py` searches "tweak" on the Packages screen and fails unless the note names
  archlinux-tweak-tool, then checks that it hides again once the search is cleared. Run on GTK4 Broadway.

### Files Modified
- `packages_gui.py`, `po/*.po`, `po/kiro-iso-builder.pot`, `locale/*/LC_MESSAGES/kiro-iso-builder.mo`,
  `tests/test_build_script.sh`, `tests/gui_smoke.py`, `CHANGELOG.md`

## 2026.11.20

### What Changed
- **The build and Done screens show only the SHA256 checksum.** The Kiro ISO build no longer writes `.md5` and
  `.sha1` files (broken hashes; the `.sig` proves where the ISO comes from), so KIB stops looking for them.

### Technical Details
- `done_gui.py` reads only `<iso>.sha256` into the checksum box; `build_gui.py` writes only the sha256 line into the
  build summary. Both still skip silently when the file is missing.

### Files Modified
- `done_gui.py`, `build_gui.py`, `CHANGELOG.md`

## 2026.11.01

### What Changed
- **The builder speaks 14 languages.** English plus Dutch, German, Spanish, French, Brazilian Portuguese, Russian,
  Hungarian, Italian, Turkish, Polish, Japanese, Simplified Chinese and Romanian. It follows the system language;
  a language dropdown in the header (before ♥ Support) picks another, with **Restart now** to apply it.
- Restart now refuses while a build runs. A restart would kill the sudo build halfway and leave its mounts behind.
- The menu entry is translated from the same catalogs. The old hand-written entries (German in the formal register, plus
  Ukrainian, Czech and European Portuguese, which are not among the 13) are gone.
- **Fits on half a screen.** In French the Configure page was 1128 px wide and got clipped on a half-screen
  window. The button rows on Configure and Packages now move whole groups to a second line when space runs out, so
  the sentences wrap instead. Widest language now: Russian, 887 px.
- A few English texts were tidied while wrapping them (dashes → semicolons, whole sentences). "Build Stopped /
  Failed" was glued from two pieces and is now two whole sentences.
- **No more warning about python-pywal.** The Build page said "Unticked but still on the ISO: python-pywal —
  python-pywal16 ships instead ()", although python-pywal left the ISO with the pywal16 swap. The old exclusion was
  still in the saved package selection; it now only warns about packages the Packages page still shows.
- **The build summary page is translated too, with a language switch** (same change as kiro-iso-builder).
  "Show summary" opens the page in the app's language; a globe menu top right (like the Kiro News page) switches to
  any of the 14 languages without regenerating, and the browser remembers the choice. Package names and the reasons
  next to them stay English.

### Technical Details
- New `kib_i18n.py` (gettext domain `kiro-iso-builder`, same as production because the nemesis package installs
  unprefixed). Reads the repo's `locale/` when run from git, `/usr/share/locale` when installed. Choice saved in
  `~/.config/kiro-iso-builder/prefs.json`; `KIB_LANGUAGE` pins a catalog and the tests pin `en`. Sibling fallback
  `pt` → `pt_BR`, `zh` → `zh_CN`.
- Never translated: `build.conf`, package/kernel/driver names, check ids, host-prep arguments, `SUDO_SENTINEL` and
  strings matched against command output and log files. Child processes keep their own
  locale handling (sudo sentinel, `LC_ALL=C` pacman), so a German UI doesn't break output parsing.
- `po/make-mo.sh` (Kiro bash template) extracts the strings, merges and compiles 13 catalogs into `locale/`, and
  writes `kiro-iso-builder.desktop` from `po/kiro-iso-builder.desktop.in`.
- Drafted by GitHub Copilot CLI (gpt-6-luna), reviewed by a second Copilot pass per language (terra for
  ja/zh/pl/ro/hu/tr/ru). Fixes applied with guards; German "Return" key and a Dutch imperative were rejected by
  hand, plural findings fixed by hand. 266 strings, 0 fuzzy, 0 untranslated in all 13. Checked off-screen
  (Broadway) in German and Russian: no cut-off labels.
- New `fn.wrap_row(*groups)`: a `Gtk.FlowBox` (no selection, not homogeneous) with one box per button group; the
  last group aligns right. A plain `Gtk.Box` made the page's minimum width the sum of its buttons. Measured with
  `Gtk.Widget.measure()` off-screen in all 14 languages; French Configure checked at 945 px.
- `reported_kept()` keeps only names in `optional_rows(editions)`. A stale exclusion stays in
  `package-selection.conf` on purpose (rows of an unticked edition come back with the user's choice), but a name that
  is no row any more matched python-pywal16's `provides` and was reported as kept. A variant whose own reason is
  empty (a plain TIER 3 line) now reads "listed elsewhere in packages.x86_64" instead of "()". New test
  `test_reported_kept_skips_stale_exclude`.
- Summary page: every UI text is written in all languages as `<span data-l="…">` children of a `.tr` group, only the
  starting language visible (`kib_i18n.CURRENT`); the search placeholder carries its languages as JSON in `data-ph`.
  New `kib_i18n.every_language(text)` reads each catalog once. The page script shows the chosen language's child or
  falls back to English, sets `document.title` from the h1, and keeps the choice in `localStorage`
  (`kib-summary-lang`, try/catch for file://). Counts stay outside the translated heading. The settings keys in
  `build_summary()` are `N_()`-marked English and translated at render time. 23 new strings, drafted by Claude
  (not Copilot-reviewed), 289 translated / 0 fuzzy in all 13; catalogs identical to kiro-iso-builder's.
  New test `test_summary_html_carries_every_language`.

### Files Modified
- `kib_i18n.py` (new), `po/` (new), `locale/` (new)
- `kiro-iso-builder.py`, `build_gui.py`, `configure_gui.py`, `done_gui.py`, `extras_gui.py`, `packages_gui.py`,
  `preflight_gui.py`, `functions.py`, `host_checks.py` (`configure_gui.py`, `packages_gui.py` and `functions.py`
  again for the half-screen fix)
- `kiro-iso-builder.desktop` (now generated)
- `tests/run-tests.sh`, `tests/gui_smoke.py`, `tests/test_functions.py`, `.codespellrc`
- `README.md`, `CLAUDE.md`, `CHANGELOG.md`

## 2026.10.25

### What Changed
- Starting the Kiro ISO Builder while it is open brings its window to the front. Before, nothing visible happened.

### Technical Details
- GTK keeps one instance per `application_id`, so a second launch runs the activate handler again in the running app. It now presents `get_active_window()` when there is one. Same fix as ATT, ohmychadwm-tweak-tool and the KiroTux premium apps. Tested on a test box (Xvfb, own D-Bus session). `_on_activate` returns before redoing the app dirs, build.conf and CSS. Still 1 window.

### Files Modified
- `kiro-iso-builder.py`
- `CHANGELOG.md`

## 2026.10.21

### What Changed
- **Build summary groups add-on families.** A Plasma build listed every `kiro-plasma-*` and `surfn-plasma-*`
  add-on as its own one-package section (17 sections). Add-ons sharing a name family now share one section:
  "Kiro-plasma add-ons (11)" and "Surfn-plasma add-ons (6)". An add-on with no siblings keeps its own section.

### Technical Details
- New `_merge_addon_families()` in `functions.py`, called in `build_summary()` after the blocks are built. The family
  is the first two dash-separated words of the add-on name. Edition blocks are left alone.
- Test: `test_summary_merges_addon_families`.

### Files Modified
- `functions.py`
- `tests/test_functions.py`
- `CHANGELOG.md`

## 2026.10.20

### What Changed
- **Build summary shows the kernel the ISO really ships.** The "Frozen, TIER 1" list showed `linux-cachyos` and
  `linux-cachyos-headers` even when another kernel was chosen (header said `Kernel linux`). It now lists the chosen
  kernel(s) and their headers instead.
  The "Pulled in" list no longer shows `clang`, `lld`, `llvm` as "required by linux-cachyos-headers" either.

### Technical Details
- The summary read the canonical `packages.x86_64`; the kernel swap only happens later in `apply_kernel()` in
  `build-the-iso.sh`. New `_with_selected_kernels()` in `functions.py` mirrors that swap, in place, for the summary
  in `read_tiers()` (frozen list) and `_shipped_names()` (the set dependencies resolve from), so every view
  agrees. `kernel="ask"` leaves the list untouched.
- Test: `test_summary_swaps_canonical_kernel_for_selected`.

### Files Modified
- `functions.py`
- `tests/test_functions.py`

---

## 2026.10.18

### What Changed
- The Packages page now marks every unticked package that will still be on the ISO, with the reason:
  "bat — still ships: required by archlinux-tweak-tool". A YouTube review unticked Flameshot, Mousepad and
  others and still found them after installing, with no warning from the builder. The status line counts
  these packages too.
- The Build page lists the same packages ("Unticked but still on the ISO") before you press Start build,
  and the build summary records them.
- The Packages page has a "Show the core packages (N)" expander. The always-shipped TIER 1/2 list is no
  longer hidden.
- The Build page has a **Show summary** button. It opens a page in your browser that lists what the build
  removes, what comes back anyway (with the reason), the edition and add-on packages, what your choices pull
  in as dependencies, and the frozen (TIER 1) and core (TIER 2) packages. A search box filters every list.
  Each build also saves this page in its log folder.
- With the xfce edition ticked, the Packages page shows a new "XFCE extras (xfce4-goodies)" section with its
  36 packages, from Mousepad, Ristretto and Parole to the panel plugins. Untick one and it is really left out.
  Before, the edition shipped the whole group, which is why the review still got Mousepad.
- The Packages page no longer shows rows that would ship anyway, because core, a ticked edition or a ticked
  add-on needs them (bat for archlinux-tweak-tool, thunar-archive-plugin for qtile). Unticking them did nothing.
  They are listed with the reason under the renamed "Show the packages that always ship" expander. The list
  follows the editions: untick qtile and thunar-archive-plugin is a normal row again. A row that only another
  ticked row brings back stays visible with its "still ships" label, since unticking that row does remove it.
- Tested on the Kiro-next live VM, which turned up two follow-ups. The Build page and the summary no longer
  report an always-shipped package that an older saved selection or an imported profile still excludes. The
  always-ship list on the Packages page now scrolls on its own; open, it used to push the window past the screen.
- A package that is both an edition extra and a normal optional package (baobab, gnome-disk-utility and
  simple-scan are in the gnome group and in TIER 3) shows as one row, in its TIER 3 category. Before, it showed
  twice with two checkboxes that didn't stay in sync.
- The Packages page folds each group to one line with a ticked/total count ("GNOME extras (gnome)  27/27"),
  opened with its arrow; Expand all and Collapse all sit next to the search box. With every desktop and window
  manager ticked the list was very long. A search still shows matches inside folded groups.
  The count sits in front of the name, right-aligned in one column, so a long category name can't push it out
  of view in a narrow window.
- Updating kiro-iso-next from Pre-flight now keeps the apps chosen on the Add apps page. When the copy had
  local changes, the update reset it and restored only the package selection, so the add-on choices were lost
  without a word. Found while testing on the Kiro-next live VM; the confirmation dialog now names add-ons too.
- The always-ship list on the Packages page now starts with "Ships with your editions": the fixed packages of
  each ticked edition, such as XFCE's whiskermenu and volume plugin, which can't be unticked because Kiro's panel
  needs them. Before, those packages appeared nowhere in the builder. The dependency part follows, and the long
  core list comes last.
- Show summary keeps the older summaries: each click writes `build-summary-YYYY-MM-DD-HHMM.html` in
  `~/.config/kiro-iso-builder-next/` instead of overwriting one `build-summary.html`.
- Start build also writes a timestamped summary to `~/.config/kiro-iso-builder-next/`, next to the Show summary
  pages, without opening it, and the build log names the file (`Summary saved: ...`).
- New test suite: `bash tests/run-tests.sh` runs unit tests for the package logic, a contract test for the
  build-the-iso.sh functions KIB depends on, ruff, and a GUI smoke test that opens every screen.
- NVIDIA driver dropdown gains **470xx** (Kepler, GTX 600/700); needs the matching kiro-iso(-next) `470xx` case.

### Technical Details
- `kept_packages(excludes, editions)` in `functions.py` resolves the build's package list the way pacman
  does. Its starting set is:
  - every uncommented line,
  - the ticked edition blocks,
  - the ticked EXTRA-APP blocks.

  Package groups are expanded, but a real package wins over a group with the same name. The dependency walk
  uses one `pacman -Si` dump and lets an already selected package satisfy a virtual dependency, so ttf-font
  providers are not flagged. An excluded package that is replaced by a variant is also reported
  (flameshot-git → "flameshot ships instead").
- The first run takes about 0.7 s (`pacman -Si` plus `pacman -Sg`, cached behind a lock) and runs in a daemon
  thread; after that, a toggle recomputes in about 20 ms on the GTK thread.
- A first version used `pactree -r` for each package. It took 26 s and over-reported virtual providers.
- The dependency walk moved out of `kept_packages()` into `_resolve()` so the summary can reuse it.
  `build_summary()` resolves twice, once for the core alone and once for the full selection. "Pulled in"
  is the difference, so base dependencies such as glibc stay out of it.
- `read_tiers()` splits the core into TIER 1 and TIER 2 at the `TIER 2` header. `read_core()` now joins them.
- `write_summary_html()` writes one self-contained file with inline CSS and JS, light and dark through
  `prefers-color-scheme`, to `~/.config/kiro-iso-builder-next/build-summary.html`. The button opens it with
  `xdg-open` from a daemon thread. At Start build a copy goes to the build's log folder next to `summary.txt`.
- kiro-iso-next now lists the xfce groups member by member under `## group: NAME [optional]` headers inside
  the edition block. `read_edition_optional()` turns the optional sections of the ticked editions into extra
  Packages categories, shown before TIER 3. `_shipped_names()` skips excluded lines in optional sections, so the
  "still ships" labels and the summary page match what the build script does.
- `_excludes()` keeps saved exclusions for rows that aren't shown, so unticking the xfce edition and ticking it
  again keeps your earlier choices. The header of `package-selection.conf` now says optional edition packages
  belong there too.
- The tests use only the standard library (`unittest`), so there's no new dependency. `tests/fixture.py` builds a
  fake kiro-iso repo and fills the sync-db and group caches directly, so the tests never call pacman or touch
  the user's clone. The contract test lifts the functions out of the real build-the-iso.sh and stubs `pacman`.
  Breaking the `## group:` parser makes 4 of the 13 unit tests fail. `tests/` is not installed by the PKGBUILD.
- `always_shipped(rows, editions)` is `kept_packages()` with every row excluded: whatever still ships then
  can't be removed from the Packages page. It runs in the existing background scan. Hidden rows are skipped by
  Select/Deselect all, the category toggles and the tri-state headers, and never saved as unticked, so the Build
  page and the summary don't report packages the user can't see. Two new unit tests cover it.
- `reported_kept()` is `kept_packages()` minus `always_shipped()` over `optional_rows()`. The Build page and
  `build_summary()` use it; "Removed" still subtracts the full kept set. The core label sits in a
  `Gtk.ScrolledWindow` (`max_content_height=220`, natural height). The fixture gained `babl` as an optional row
  that only `gimp` brings back. 16 unit tests.
- `package_rows(editions)` builds the Packages categories and drops edition extras that are also TIER 3 lines;
  `optional_rows()` uses it. The build script needs no change: one exclusion comments out both lines.
- Groups start folded; `_expanded` keeps the opened ones for the session. `_apply_filter` shows a row only when
  its group is open or a search is active, and `_sync_header` keeps the count over the rows that aren't hidden.
- `git_force_update_argv(repo, keep_paths)` backs up every file in `keep_paths` (selection and additions)
  around `git reset --hard @{u}` and cleans up its backup folder on failure. A new test builds a real origin and
  clone and checks both files survive while the rest is reset; it fails with the old behaviour.
- `read_edition_fixed(editions)` returns the lines of the ticked edition blocks outside optional sections; it
  feeds the new part of the list and its count. A unit test covers it (19 tests).
- The fixture also points `CONFIG_DIR` at the fake repo before the app module loads, so the GUI smoke test no
  longer creates folders in the real `~/.config/kiro-iso-builder-next` (seen on a live VM).
- `_save_summary_page` builds the summary once and writes it twice: `build-summary.html` in the build's log
  folder (unchanged) and the default timestamped path from `write_summary_html`.

### Files Modified
- `configure_gui.py`
- `functions.py`, `packages_gui.py`, `build_gui.py`, `README.md`, `CLAUDE.md`, `tests/`

## 2026.10.01

### What Changed
- The pre-flight **archiso** check now checks the version as well as whether archiso is installed. From
  today, `build-the-iso.sh` needs archiso 91 or newer, because every boot entry ends in `%KERNEL_PARAMS%`
  and only mkarchiso 91+ replaces it. Before, a host on archiso 90 showed green in pre-flight and the
  build then stopped minutes in, at Phase 4. Now pre-flight shows a FAIL up front: "archiso 90-1 is too
  old — needs 91-1+; run sudo pacman -Syu".

### Technical Details
- The minimum is not hardcoded. `_archiso_required()` reads `local required="…"` from
  `check_archiso_version` in the clone's `build-the-iso.sh`, so the GUI and the CLI build always agree.
  A clone without that function means no minimum, so older trees still pass.
- The comparison uses `vercmp`, the same as the shell check.
- The FAIL's one-click fix is a **full system upgrade**: `host-prep.sh`'s new `upgrade_system` runs
  `pacman -Syyu --noconfirm` under pkexec, with the output streaming into the Fix log, and warns to reboot if
  the kernel was upgraded. It is never `pacman -S archiso` alone, which would be a partial upgrade. The message
  says the fix upgrades the whole system. This needs a kiro-iso-next clone that has `upgrade_system`
  (`b44e4f8`); the "up to date" check pulls it in.
- If the clone doesn't have `upgrade_system` yet, the row says "update the kiro-iso-next clone first (row
  above)" and offers no fix. Fix all never updates the clone (by design), so before this the archiso fix
  failed without explanation on a stale clone. Found in a live test: archiso 90-1 → 91-1 worked once the
  clone was updated. `_hostprep_has()` looks for `<func>() {` in the clone's `host-prep.sh`.
- Tested: real 91-1 → OK; faked 90-1 → FAIL with the message; no build script → OK.

### Files Modified
- `host_checks.py`
- `CLAUDE.md` (kiro-iso contract: KIB reads the archiso minimum from `build-the-iso.sh`)
- `.codespellrc` (new): allow `uptodate`, an existing check key the pre-commit spellcheck flagged

## 2026.09.28

### What Changed
- Added `ruff.toml` pinning ruff to the classic rule set. ruff 0.16 widened its implicit rules, so the
  global pre-commit hook started rejecting commits over untouched code (BLE001, PLW1510, I001, ...).

### Technical Details
- Same file as archlinux-tweak-tool: `line-length = 120`, `select = ["E4", "E7", "E9", "F"]`, `E402`
  ignored for `gi.require_version()`. `ruff check .` passes with no code changes.

### Files Modified
- `ruff.toml` (new)

## 2026-09-11 — Default kernel pairing follows the monthly rotation

### What Changed
The shipped default in `DEFAULTS["kernel"]` moved from `linux-cachyos linux-zen` to
`linux linux-lts`, matching the kernel pairing chosen for the October ISO. The Kiro ISO now
rotates its main + backup kernel pairing each month, so this default is expected to move again
rather than settle.

### Technical Details
No structural change was needed — the builder was already kernel-agnostic. The Configure screen
has always exposed **First kernel (boots the live ISO)** and **Second kernel (optional)** and
writes them as a space-separated `kernel=` line into `build.conf`, which `build-the-iso.sh` reads
as `PRIMARY_KERNEL` + fallback. `KERNEL_FALLBACK` (the curated pre-Refresh dropdown list) already
carried `("core", "linux")` and `("core", "linux-lts")`, and the VirtualBox DKMS headers map in
`done_gui.py` already mapped `[linux]=linux-headers [linux-lts]=linux-lts-headers`, so both October
kernels were selectable and buildable without further edits.

This pairs with the `apply_kernel()` rework in the ISO repos, where the live fallback boot entry
stopped being hardcoded to `linux-zen` — without that, a `linux linux-lts` build silently produced
an ISO with no bootable entry for its backup kernel.

### Files Modified
- [configure_gui.py](configure_gui.py)

---

## 2026-07-26 — Per-edition extras pages show up without a restart

### What Changed
On a machine that does not have the `kiro-iso-next` clone yet, ticking **plasma** on Configure did
not reveal the **4 · Plasma extras** page in the sidebar — it appeared only on the *next*
launch. The conditional per-edition pages were built once, in `BuilderWindow.__init__`, from
`fn.edition_extras()`, which parses the EXTRA-APP blocks in `archiso/packages.x86_64`. With no
clone at import time that list is empty, so the page was never created for that session;
Pre-flight's clone/locate calls `fn.refresh_paths()`, which repairs the paths but never
revisited the stack. The Configure checkboxes already coped with this (`_populate_editions`
rebuilds after the clone) — the pages now do too.

### Technical Details
- New `BuilderWindow.sync_edition_pages()` — idempotent: creates a page for every edition that
  has scoped EXTRA-APP blocks, drops pages for editions that vanished, no-ops when the set is
  unchanged. Called once at startup and again at the top of `update_edition_pages()`, so it
  re-runs whenever Configure loads or an edition is ticked.
- `Gtk.Stack` can only append and `GtkStackSidebar` follows stack order, so the pages after
  "4 · Add apps" are lifted out and re-added behind the edition pages to keep wizard order.
  Per-page visibility and the visible child are preserved across the shuffle. Titles are needed
  again on re-add, hence the new `page_titles` dict and the `_add_page()` helper that all pages
  now go through.
- The list of pages to put back is snapshotted **before** the prune, so the removal path (an
  edition losing its EXTRA-APP blocks, or a relocate to a clone without them) drops just that
  page instead of taking Build and Done down with it.
- Verified headless (window never presented): clone-present startup unchanged; clone found
  mid-session now yields `1 · Pre-flight … 4 · Add apps, 4 · Plasma extras, 5 · Build, 6 · Done`;
  edition-disappears leaves the six fixed pages intact.
- Identical change applied to the nemesis (beta) builder to keep the two in lockstep.

### Files Modified
- **`kiro-iso-builder.py`** — `sync_edition_pages()`, `_add_page()`, `page_titles`; `__init__` and
  `update_edition_pages()` now delegate page creation to the sync.

## 2026-06-30 — Added the ♥ Support button + funding dialog to the header bar

The header bar had no Support action — fish-tweak-tool shipped one but the builder was
missed. Added a `♥ Support` button (`pack_end`) to the window's `Gtk.HeaderBar`, opening
a modal "Support Kiro" dialog with the five funding channels (GitHub Sponsors, Ko-fi,
Patreon, YouTube membership, PayPal). Mirrors fish-tweak-tool's implementation: same
`_FUNDING` list (kept in sync with `kiro-website .github/FUNDING.yml`), `_open_url` via
`Gtk.UriLauncher`, and `_show_support_dialog`. New `.support-button` CSS (Kiro pink
`#e0567a`) in `style.css`; the dialog reuses the existing `.dim-label` class. This is the
nemesis (beta) builder — kept in lockstep with the production builder.

## 2026-06-29 — Added to the new "Kiro Apps" menu

Appended `X-Kiro-Apps;` to `kiro-iso-builder.desktop` so the builder appears in the new
Kiro Apps launcher folder (menu/directory defined in `kiro-dot-files` +
`kiro-system-files`). Non-destructive — still shows under System/Settings.

## 2026-06-27 — Fix `tput: unknown terminal "unknown"` build failure (exit 3)

Builds launched from a desktop session (reported on Arch + MATE) failed immediately
with `tput: unknown terminal "unknown"` and `Build failed (exit 3)`. The build runs
under our own PTY, which makes `build-the-iso.sh`'s `[[ -t 1 ]]` true so it calls
`tput`; MATE launches GUI apps with `TERM=unknown`, and `tput` aborts under the
script's `set -euo pipefail`. The previous guard used `env.setdefault("TERM", ...)`,
which only fires when `TERM` is *absent* — a junk value like `unknown` slipped
through. Since we own the PTY, `functions.py` now **forces** `TERM=xterm-256color`
unconditionally.

- **`functions.py`** — `run_in_pty`: `env["TERM"] = "xterm-256color"` (was `setdefault`).

## 2026-06-24 — Build screen Back button respects per-edition extras pages

### What Changed
- On the **5 · Build** screen, **← Back** jumped straight to **4 · Add apps**, skipping the
  conditional per-edition page (e.g. **4 · Plasma extras**) that slots in between Add apps and
  Build when an edition is ticked. Back now lands on the last *visible* page before Build.

### Technical Details
- `build_gui.py`: the Back button was hardcoded to `navigate("extras")`. Changed it to
  `navigate_relative(self, -1)` — the same relative-step helper the Extras pages already use to
  hop over hidden per-edition pages. From Build it steps to the previous visible page: the edition
  extras page if shown, otherwise Add apps.

### Files Modified
- `build_gui.py`

---

## 2026-06-23 — Log OSC-escape fix + "Select all" on extras/add-apps pages

### What Changed
- The build log was leaking the literal text `]3008;start=…;comm=sudo;targetuser=root…` and a
  matching `]3008;end=…\` line around each `sudo` invocation. These are OSC command-tracking
  escape sequences emitted by `sudo`; `strip_ansi()` was only removing OSC strings terminated by
  BEL (`\x07`), but this marker is terminated by ST (`ESC \`), so the whole sequence fell through
  and rendered as garbage. Widened the OSC branch to accept either terminator.
- Added a **Select all** button to the extras/add-apps toolbar, beside the existing **Deselect
  all** — the page starts with nothing ticked, so a one-click "tick everything" is the natural
  counterpart. Both share the existing `_set_all()` helper.

### Technical Details
- `functions.py`: `_ANSI_RE` OSC branch changed from `\x1b\][^\x07]*\x07` to
  `\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)` — matches an OSC string up to the first BEL **or** ST. The
  `[^…\x1b]` guard stops the run at an embedded ESC so a stray opener can't swallow following
  escapes. CSI colour codes and BEL-terminated OSC (window-title) still strip exactly as before;
  verified against reproduced `sudo` OSC-3008, OSC-BEL, and CSI samples.
- `extras_gui.py`: new `all_btn` wired to `self._set_all(True)`, appended to the toolbar before
  `none_btn`. Tri-state category headers re-sync via the existing `_set_all` path, so no extra
  state handling was needed.

### Files Modified
- `functions.py`
- `extras_gui.py`

## 2026-06-20 — Edition-conditional "Extras" pages (Plasma first)

### What Changed
- New behaviour: when an edition that has scoped optional apps is ticked on Configure, a
  dedicated **"<Edition> extras"** page appears in the sidebar (e.g. "Plasma extras" when
  Plasma is ticked), listing only that edition's opt-in apps with nothing ticked by default.
  Untick the edition and the page disappears. The first user is the `kiro-plasma-*` set
  (added to `kiro-iso-next`'s `packages.x86_64`). The design is edition-generic — any future
  edition with scoped EXTRA-APP blocks gets its own page with no further code change.
- Plasma-scoped apps no longer clutter the global "Add apps" page.
- Added a third subtitle line to every edition extras page — "Consider these a work in
  progress." — flagging the scoped optional apps as not yet final.

### Technical Details
- **Marker**: EXTRA-APP gains an optional 4th field — `… | <repo> | <editions> >>>` (absent =
  global, unchanged). The build is untouched: `apply_package_additions()` matches on the key
  only, so the extra field is ignored there.
- `functions.py`: widened `_EXTRA_START_RE` for the optional editions group; `read_extra_apps()`
  now yields `editions` per app; added `extra_app_keys(edition)`, `edition_extras()`, and
  `reconcile_additions(catalog_keys, ticked_keys)` — the last merges one page's selection into
  the shared `package-additions.conf` without clobbering other pages (catalogs are disjoint).
- `extras_gui.py`: `ExtrasScreen(window, edition=None)` — `_in_scope()` filters apps to the
  page's scope and drops empty categories; `_save()` uses `reconcile_additions()`; nav uses the
  new relative stepper so conditional pages slot in cleanly.
- `kiro-iso-builder.py`: builds one hidden `ExtrasScreen` per `edition_extras()` after "Add
  apps"; `update_edition_pages()` toggles each `StackPage.visible` from Configure's live ticks
  (and purges a page's keys when it goes hidden); `navigate_relative()` steps Back/Continue
  across only the visible pages.
- `configure_gui.py`: edition checkbox toggles and `_load()` now call
  `window.update_edition_pages()` so pages appear/disappear immediately and on startup.
- Verified: ruff clean; parser round-trips the 5 Plasma blocks as `editions=['plasma']` and
  existing blocks as `[]`; all modules byte-compile.

### Files Modified
- `functions.py`, `extras_gui.py`, `configure_gui.py`, `kiro-iso-builder.py`

## 2026-06-20 — Configure screen no longer pins the window height

### What Changed
- The window could not be made shorter (≈1080px tall, mouse-resize blocked), most visibly on Plasma.
  Cause: the Configure screen stacked its whole form directly in a vertical Box with no scroller, so
  its large minimum height became the window's minimum height — and since `Gtk.Stack` sizes to its
  largest child, that pinned the height on every screen, not just Configure. Wrapped the form in a
  `ScrolledWindow` (matching every other screen) so it scrolls and the window can shrink freely.

### Technical Details
- `configure_gui.py`: the big form card is now placed inside `Gtk.ScrolledWindow(vexpand=True)`
  before being appended to `self.widget`; title/sub stay above and status/nav below the scroller,
  same layout idiom as `packages_gui.py` / `extras_gui.py`. ruff clean.

### Files Modified
- `configure_gui.py`

---

## 2026-06-15 — Localize the desktop entry

### What Changed
- Added a translated `Comment` and a new `GenericName` ("ISO Builder") to `kiro-iso-builder.desktop`
  in 14 languages (de, fr, nl, es, it, pt_BR, pt, ru, pl, uk, zh_CN, ja, tr, cs). Brand `Name` and
  technical `Keywords` stay English. Mirrored identically from/to the production repo.

### Files Modified
- `kiro-iso-builder.desktop`

---

## 2026-06-11 — Kernel picker: full repo list + source filter + type-to-search

### What Changed
- **The kernel dropdowns now offer every kernel the repos carry**, not a hardcoded list of
  five. The list is whatever `list-kernels.sh` reports (every package with a matching
  `-headers`) — the whole `linux-cachyos-*` family, `linux-xanmod-*`, the pinned LTS series,
  and CPU-microarch builds (`linux-x64v*`, `linux-znver*`).
- **New "Kernel source" filter** above the two dropdowns — *All / Official Arch / CachyOS /
  Chaotic* — so the now-large list stays navigable.
- **Type-to-search inside each kernel dropdown** (native GTK dropdown search).
- The list is now **detected automatically on first visit** to the Configure screen, so the
  dropdowns are rich without a click; the old "Detect available kernels" button is kept,
  relabelled **"Refresh kernels"**, for a manual re-detect after a repo sync.
- **Enable the `[cachyos]` repo on demand to unlock its exclusive kernels.** A few CachyOS
  flavors (`linux-cachyos-eevdf`, `-hardened`, `-server`, `-bmq`, …) live only in the
  `cachyos` repo, which Kiro ships disabled by default. Two opt-in paths, both wired to the
  new `enable_cachyos` host-prep (one polkit prompt, then an auto-refresh):
  - **Configure screen** — an "Enable CachyOS repo" button that appears *only when the repo
    is off*, so a normal build never sees it. Click it → the repo is uncommented → the kernel
    list refreshes and the CachyOS-only flavors appear. This is the path that lets you turn
    cachyos on *in order to pick* one of its kernels from a clean off-state.
  - **Pre-flight** — the Kernel-package(s) check also offers the same fix if a cachyos-only
    kernel is already selected (e.g. via an imported build profile) while the repo is off.

### Technical Details
- `functions.py` — new `list_kernels_with_repo()` runs `list-kernels.sh --with-repo` and
  returns `[(repo, kernel), …]`; `list_kernels()` (names-only) is unchanged.
- `configure_gui.py` — a master `_kernel_pairs` list drives both dropdowns via
  `_populate_kernels()`, narrowed by `_filtered_kernel_names()`. Kernels are bucketed by
  `_source_of()`: **CachyOS by name** (`linux-cachyos*`) because cachyos kernels are served
  from *both* the `cachyos` and `chaotic-aur` repos, the rest by serving repo
  (`core`/`extra`/`multilib` → Official Arch, else Chaotic). Search via
  `set_enable_search(True)` + a `Gtk.PropertyExpression` on the `StringList`'s `string`.
  Switching the filter off the current pick resets the dropdown gracefully. The curated
  five-kernel list survives as the offline fallback. `_save()` is unchanged — still writes
  `kernel = "<first> [second]"`.

### Files Modified
- `configure_gui.py`, `functions.py`, `host_checks.py`

## 2026-06-11 — Build log: fix auto-follow regression from scroll-lock

### What Changed
- **The build log follows the tail again.** The scroll-lock change (below) gauged "am I at
  the bottom?" from the scrollbar geometry on every line, but the `TextView` relayouts
  *after* the insert — so during a fast stream a line lands a few pixels short of the bottom,
  the next line reads "not at bottom", and the follow latch breaks for the rest of the build
  (the view froze mid-output while phases kept advancing). Now it follows reliably, and
  scrolling up to read still parks the view — back to the bottom resumes following.

### Technical Details
- `build_gui.py` — replaced the per-line geometry guess with a `self._follow_tail` flag,
  flipped only by a real user scroll (`value-changed` handler, guarded by `_auto_scrolling`
  so our own scrolls don't count). Auto-scroll now reaches the true end via
  `GLib.idle_add` + `adj.set_value(upper - page_size)` (after relayout) instead of
  `scroll_mark_onscreen`, which lagged. Dropped the now-unused end `Gtk.TextMark`.

### Files Modified
- `build_gui.py`

## 2026-06-11 — Build log: scroll-lock (stay where you scrolled)

### What Changed
- **Build-log scroll-lock.** The build log force-scrolled to the bottom on every new line,
  so scrolling up to read earlier output snapped you straight back down. It now follows the
  tail only when you're already at the bottom — scroll up and the view stays put; scroll
  back to the bottom and it resumes following. Standard log-viewer behaviour.

### Technical Details
- `build_gui.py` `_log()` — reads the scroller's vadjustment
  (`value + page_size >= upper - 4`) *before* inserting, and only calls
  `scroll_mark_onscreen()` when already at the bottom. Uses one persistent end-mark instead
  of creating a new `Gtk.TextMark` per line.

### Files Modified
- `build_gui.py`

## 2026-06-10 — Launcher reports the single-instance case

### What Changed
- **Launcher now reports the single-instance case.** Running `kiro-iso-builder` while a
  window is already open used to exit silently with no new window (GTK re-focuses the
  existing one). It now prints "Kiro ISO Builder is already running — re-focusing that
  window. Close it first to launch a fresh instance."
- **Reverted the "Fresh disk" QEMU toggle** added earlier today. The QEMU test disk is
  back to being wiped on every "Test in QEMU" click (`disk.unlink()`), so every run
  starts from a clean target — matching VirtualBox. Reason: with QEMU's `-bios` firmware
  mode the UEFI NVRAM boot entry is not persisted, so a reused disk still loops back into
  the ISO rather than booting the install; the persistence added complexity without
  delivering a bootable installed system.
- **Done screen note.** Added an ATT-orange caption under the buttons: "Note: the test VM
  only boots the ISO once to check the installer — it cannot reboot into an installed
  system. Test a real install on hardware." — making the test-button behaviour explicit.

### Technical Details
- `_test_disk()` always `unlink()`s + recreates `~/.cache/kiro-iso-builder/kiro-test.qcow2`;
  the Done-screen checkbox is removed.
- `kiro-iso-builder.py` registers the `Gtk.Application` before `run()` and checks
  `get_is_remote()` to detect the already-running primary.

### Files Modified
- `done_gui.py`
- `kiro-iso-builder.py`

---

## 2026-06-09 — Configure: drop unshipped lxqt/deepin from the desktop classifier

### What Changed
- **`configure_gui.py`** — removed `lxqt` and `deepin` from the `DESKTOPS` set. Neither has an
  `EDITION-BLOCK` in `packages.x86_64`, so `list_editions()` never surfaced them and they were
  dead entries; we are not shipping either edition.

### Files Modified
- `configure_gui.py`

## 2026-06-09 — Configure: "Bump version before building" moved into Advanced

### What Changed
- **`configure_gui.py`** — the **Bump version before building** toggle is now the first row
  inside the **Advanced** expander (with Clean pacman cache / Remove build folder), instead of
  sitting out on the main Configure form. Behaviour unchanged — still writes `bump_version`.

### Files Modified
- `configure_gui.py`

## 2026-06-09 — Done screen: checksums show the ISO name first, with the algorithm labelled

### What Changed
- **`done_gui.py`** — the checksum list now reads `<filename>  <ALGO>:  <hash>` (e.g.
  `kiro-next-…iso  SHA256:  bf0ae…`) instead of the raw `sha256sum` order `<hash>  <filename>`,
  so the eye lands on the ISO name first and each line says which algorithm it is. New module
  helper `_filename_first(text, label)` reorders the line and injects the label (handles both
  the two-space text format and the `*` binary-mode marker). Display-only — the
  `.sha256/.sha1/.md5` files keep the standard order so `sha256sum -c` still works.

### Files Modified
- `done_gui.py`

## 2026-06-09 — New "Add apps" page: opt-in apps the ISO doesn't ship

### What Changed
- **New wizard page `4 · Add apps`** (`extras_gui.py`, `ExtrasScreen`) — the mirror image of
  the Packages page. Where Packages is "all ticked, untick to remove", Add apps is **nothing
  ticked, tick to add**: a curated set of apps Kiro deliberately leaves off the base image.
  Ticking an app bakes it into the built ISO. Seeded from ATT's catalogs — **Office** (suites,
  mail, editors, PDF/notes, scanning — LibreOffice/OnlyOffice/WPS/…). 24 apps / 5 categories.
  (AI tools were dropped from the ISO builder — they belong post-install in ATT's AI page, where
  aichat + Jan were added alongside the existing Ollama/Claude Code/etc.)
- **`functions.py`** — `read_extra_apps()` auto-discovers the catalog from the new `EXTRA-APP`
  blocks in the kiro-iso `packages.x86_64` (same one-source-of-truth pattern as `read_tier3()` /
  `list_editions()` — a new app appears in the GUI with no code change). `read_additions()` /
  `write_additions()` (+ `read_additions_file` / `write_additions_file` for Save/Import app list)
  read and write `build-scripts/package-additions.conf`, storing selected app **keys**.
- **Navigation** (`kiro-iso-builder.py`) — registered between Packages and Build; Build/Done
  renumbered to `5`/`6`. Packages "Save & Continue" and Build "Back" now route through Add apps.

### Why
- KIB could only *subtract* from a fixed package set. Erik wanted the reasoning turned the other
  way for apps we don't ship — pick what to **add** — seeded from ATT (AI included, to promote
  the Claude/AI-on-Kiro story). Premise 1 ("always buildable as production, as-is") is preserved
  structurally: nothing ticked ⇒ empty `package-additions.conf` ⇒ the standard Kiro.

### Technical Details
- **Catalog lives in `kiro-iso` `packages.x86_64`, not in KIB** — commented `EXTRA-APP` blocks
  the build uncomments (see kiro-iso CHANGELOG). KIB keeps zero package data of its own.
- **Repo-resolution reality:** the bakeable list is curated to packages that resolve in the
  build's enabled repos (`extra`/`chaotic-aur`/`cachyos`/`nemesis_repo`). ATT's AI tools that are
  AUR/pip/npm-only (aider, opencode, open-webui, lm-studio) **cannot** be baked into an ISO. The
  AI category was ultimately dropped from the ISO builder entirely — AI tooling is a post-install
  concern that belongs in ATT's AI page (where aichat + Jan were added), not baked into the image.
- `ExtrasScreen` reuses the Packages screen's tri-state/search/save-import scaffolding, but each
  checkbox is one **app** (multi-package apps like WPS = one tick), defaults unticked, and a
  tooltip shows the app's repo + package set.

### Files Modified
- `extras_gui.py` (new), `functions.py`, `kiro-iso-builder.py`, `packages_gui.py`, `build_gui.py`

## 2026-06-09 — Packages screen: ticked = ships (inverted from "tick to remove")

### What Changed
- **`packages_gui.py`** — flipped the checkbox meaning so it reads naturally: a **ticked box
  now means the app ships on the ISO** (was: ticked = removed). Everything is **ticked by
  default**, which is exactly the standard/production Kiro — so "build it the way it is now"
  stays the zero-click default. "Select all" → production; "Deselect all" → minimal base.
- Header reworded into plain language on three orange lines — no "TIER 3" jargon (a user
  doesn't know what a tier is): "If everything is selected you have the standard Kiro ISO." /
  "Unselect what you do not want." / "Core packages always ship and aren't listed here."
  Status line now reads "Packages that will ship: N/total  (M left out)" instead of
  "…removed from the iso".
- De-jargoned the empty-state message too: "No TIER 3 packages found in packages.x86_64." →
  "No optional apps were found to choose from."

### Why
- The old screen was self-contradictory: a *checked* box meant "remove this", giving the
  dissonant "tick any you want REMOVED" + "removed: 83/83". Erik asked to turn the reasoning
  around — select what ships, not what's removed. The file's own top docstring already
  described this model ("Unticked packages are written to package-selection.conf"); this aligns
  the code to it.

### Technical Details
- **Backend and build contract are untouched** — `package-selection.conf` is still an *exclude*
  list and an empty list still ships the full TIER-3 set (= production), so premise 1 ("always
  buildable as-is") is structurally guaranteed. The change is purely the GUI's checkbox
  polarity + default state + labels.
- Inverted five call sites in `packages_gui.py`: `_populate` (`set_active(pkg not in excluded)`),
  `_apply_excludes` (same), `_save` / `_on_save_ready` (excludes = the *unticked* packages),
  and `_update_status` (count the ticked = shipping). `done_gui.py` / `configure_gui.py` operate
  on the exclude *set*, which didn't change, so their "N package(s) removed" wording stays correct.

### Files Modified
- `packages_gui.py`

## 2026-06-09 — Default-session auto-follows a ticked desktop; status in ATT orange

### What Changed
- **`configure_gui.py`** — the **Default session** dropdown now auto-follows the preferred
  edition (**a full desktop wins > flagship `ohmychadwm` > first ticked**) instead of just the
  first ticked edition. So ticking **plasma** (or any desktop) makes it the boot session
  automatically — forgetful users no longer end up booting `ohmychadwm` with a desktop they
  picked. A value the **user selects in the dropdown is kept** (override flag, set only on a
  real user pick via `notify::selected` guarded by `_ds_updating`); a saved WM in `build.conf`
  loses to a ticked desktop on load, while a WM-only build keeps its saved WM default.
- **`configure_gui.py`** — the validation **status label is now ATT brand orange**
  (`att-orange-note`, `#FFA500`) instead of dim grey, so messages like "Tick at least one
  desktop or window manager — an ISO needs a session" actually read as a warning.

### Why
- Mirrors the same **DE > ohmychadwm > first** fallback added to `apply_editions` in
  kiro-iso-next's `build-the-iso.sh`. The GUI writes `default_session` explicitly, so without
  this the build-side fallback never fired and a deliberately selected desktop lost to the WM.
- The DE list in `configure_gui.py` (`DESKTOPS`) and the one in `build-the-iso.sh` must stay in
  sync when a desktop is added.

### Files Modified
- `configure_gui.py`

## 2026-06-09 — Configure screen: Editions (window-manager) picker

### What Changed
- **`configure_gui.py`** — new **Editions (window managers)** section on the Configure screen:
  a checkbox per edition, with the note "XFCE is always included as the base / fallback
  session." Ticking writes `editions="…"` to `build.conf` (the same knob the CLI build reads),
  so GUI users can compose XFCE + the window managers they want. `DEFAULTS["editions"] =
  "ohmychadwm"`; Reset and Import-profile flow through it.
- **`functions.py`** — added `list_editions()` (mirrors `list_kernels()`): the checkboxes are
  **auto-discovered from the `EDITION-BLOCK` markers** in the kiro-iso `packages.x86_64`, so
  new editions (bspwm, …) appear in the GUI automatically with no code change. Also made
  `set_conf()` **append a key when it isn't present** (previously it silently skipped a key
  missing from an older live `build.conf`).

- **`functions.py` / `kiro-iso-builder.py`** — the nemesis (beta) builder now **always targets
  `kiro-iso-next`** (`REPO_NAME` hardcoded) and uses its **own config dir**
  `~/.config/kiro-iso-builder-next`, so it can't inherit the production builder's saved repo path
  (which pointed at a `kiro-iso` clone with no edition blocks → empty Editions section). The now-
  redundant **`--dev` flag was removed** (the nemesis IS the beta builder, so it no longer needs a
  toggle to reach `kiro-iso-next`). The `/usr/share` discovery fallback uses `REPO_NAME` instead of
  a hardcoded `kiro-iso`.

- **`configure_gui.py`** — relabelled the section "Editions (window managers)" → "Editions
  (desktops & window managers)" and tweaked the note, now that a full desktop (cinnamon) appears
  among the auto-discovered editions.
- **`configure_gui.py` — XFCE-optional Configure follow-ups** (XFCE is no longer forced on the
  ISO): (1) fixed the now-false "XFCE is always included" note → "Tick the editions to include —
  each becomes a session you can pick in SDDM"; (2) added a **Default session** dropdown that lists
  only the *ticked* editions (live-updates as you tick/untick) and writes `default_session`, so
  unticking XFCE can't leave a stale default pointing at a missing session; (3) added **`none`** to
  the NVIDIA-driver dropdown with a one-line hint ("Pick 'none' if you have no NVIDIA GPU
  (AMD/Intel/VM) — no proprietary driver is baked in"). DEFAULTS gained `default_session="xfce"`
  and `editions="xfce ohmychadwm"`.
- **`configure_gui.py` — "T" layout for editions.** Split the flat checkbox list into two blocks: a
  **Desktops** row (horizontal) and a **Window managers** column (vertical) — forming a T, with the
  default-session dropdown beneath both. A small `DESKTOPS` set (`xfce, cinnamon, plasma, gnome,
  mate, budgie, lxqt, deepin`) classifies each auto-discovered edition; anything else is a WM. All
  multi-select (tick everything if you want). New WMs still auto-appear; a new full desktop needs
  its name in `DESKTOPS` (one line).
- **`configure_gui.py` — honesty + safeguard.** (1) Reworded the NVIDIA-driver hint to drop the
  word "proprietary" (the default `nvidia-open-dkms` is NVIDIA's *open* kernel modules, so
  "proprietary vs not" was misleading): now "No NVIDIA GPU (AMD/Intel/VM)? Pick 'none' — no NVIDIA
  driver is baked in. The other options each bake that NVIDIA driver set." — true for any choice.
  (2) **Safeguard:** Save & Continue is blocked (with a clear message) if **no edition is ticked**,
  so the GUI can't produce a session-less ISO.

### Why
Closes the CLI↔GUI loop on the new TWM-edition feature (kiro-iso-next: `editions=` /
`EDITION-BLOCK` blocks). The ISO side is verified on an installed Kiro-next system
(XFCE + ohmychadwm + i3, default XFCE); this surfaces the same choice in the builder.
Nemesis (beta) first, per repo policy.

### Technical Details
- Editions are the source of truth in `packages.x86_64` (the build toggles those blocks); the
  GUI reads the marker names rather than hardcoding a list — verified live: the control builds
  `[ohmychadwm, i3]`, reflects the saved `build.conf`, and Reset leaves only `ohmychadwm`.
- Out of scope (full-DE phase): `default_session` control, XFCE-as-removable.

### Files Modified
- `configure_gui.py`, `functions.py`, `CHANGELOG.md`

## 2026-06-08 — Done screen: Burn the ISO to a USB stick (mintstick)

### What Changed
- **`done_gui.py`** — added a **Burn to USB** action to the Done screen. When
  `mintstick` is installed it launches `mintstick -m iso -i <iso>` with the
  freshly built ISO preselected; when it's missing, an **Install USB writer**
  button installs it first (`pkexec pacman -S --needed --noconfirm mintstick`),
  then flips to the Burn button — mirroring the existing QEMU/VirtualBox
  install-or-launch pair.

### Why
- The Done screen could test-boot the ISO in a VM but had no way to get it onto
  physical media — the obvious final step. mintstick self-elevates and makes the
  user pick the target USB device, so KIB needs no `pkexec`, no device
  enumeration, and no raw `dd` (no risk of writing the wrong disk from the
  builder). Launch is a direct `Popen` as the normal user, matching `_test_vm`.

### Files Modified
- `done_gui.py`

## 2026-06-08 — Pre-flight Re-check re-discovers the clone (catches a deleted folder)

### What Changed
- **`preflight_gui.py`** — `refresh()` (the **Re-check** button) now calls
  `fn.refresh_paths()` before running the checks, re-running clone discovery.

### Why
- `check_repo()` only tests the cached `fn.BUILD_SCRIPTS` global (set once at app
  startup); it never re-stats the disk. So after the user deleted the clone folder
  on disk, Re-check still reported the clone as **Found** at the stale path, and
  the update check degraded to a misleading "couldn't check for updates
  (offline?)". Only restarting the app cleared it (discovery re-runs at import).
  Re-check now reflects reality without a restart.

### Files Modified
- `preflight_gui.py`

## 2026-06-08 — Configure: stop wiping unsaved kernel/driver picks on revisit

### What Changed
- **`configure_gui.py`** — `on_show()` now loads from `build.conf` only on the
  first successful visit, guarded by a new `self._loaded` flag. Revisiting the
  Configure screen via the sidebar keeps the in-memory dropdown state instead of
  re-reading `build.conf` and snapping the kernel/NVIDIA picks back to defaults.

### Why
- Selections are only written to `build.conf` by **Save & Continue** (`_save`).
  Navigating away via the sidebar never saves, so the unconditional reload on
  every `on_show` silently discarded a user's kernel choices when they went
  Configure → Pre-flight → Configure.
- The flag is set only after a *successful* load, so a still-missing `build.conf`
  (clone not done yet) keeps retrying on later visits — the clone-then-configure
  path is unaffected. Pre-flight's repo reset explicitly preserves `build.conf`
  (`preflight_gui.py`), so there is no on-disk change Configure needs to re-read
  after the first load.

### Files Modified
- `configure_gui.py`

## 2026-06-08 — Never move/adopt the HQ source repo (mirrors production)

### What Changed
- **Removed the repo-move behaviour** (`preflight_gui.py`): picking a folder no
  longer `shutil.move`s an existing clone — it just points the app at the target
  and clones fresh. Dropped `_confirm_move`/`_on_move_confirmed`/`_on_moved` + the
  `shutil` import.
- **Dropped the HQ-sibling auto-discovery** (`functions.py find_build_scripts`):
  no longer adopts `APP_DIR.parent/<repo>`; defaults to `~/<repo>`.

### Why
- On **hq** the builder discovered the sibling `KIRO-ISO-CALAMARES/kiro-iso` and
  *moved* it to the chosen/default spot — scattering the source repo into
  `~/Music`, `~/Desktop`, `~/kiro-iso`. The builder must never move, adopt, or
  build inside a Kiro-HQ source folder. Mirrors the same fix in the production
  `kiro-iso-builder`.

### Files Modified
- `preflight_gui.py`, `functions.py`

## 2026-06-08 — Pre-flight clarity: clone wording, grouped checks, one build folder

### What Changed — one build folder, surfaced up front (KISS)

The "where does my stuff go?" decision was split in two and both halves were buried:
the **clone path** sat mid-Pre-flight behind the checks, and the **build output**
(`home` vs `local`) was a dropdown on the Configure screen among nvidia/kernels. That
split confused cyberagency on Discussions #39.

Collapsed it to one decision: the user picks a **single folder** on Pre-flight and the
clone, the `kiro-build` work dir and the `kiro-Out` ISO all live under it. The separate
"Build location" choice is gone. The default case is unchanged — default clone
`~/kiro-iso` → `~/kiro-build` / `~/kiro-Out`, exactly as before; only the unusual
"non-home clone + home output" combo collapses.

- **No build-script change.** The build script's existing `build_location=local` branch
  already puts build/out next to the clone, and `resolve_repo_dir` already appends
  `kiro-iso` to the picked folder (clone-parent == chosen base). So the whole change
  stays inside the builder app; `build-the-iso.sh` / `build.conf.defaults` untouched.
- **`functions.py`** — `build_output_base()` replaced by `build_base_dir()` (always the
  clone's parent, or the chosen/default clone-parent before a clone exists);
  `build_folder()`/`out_folder()` derive from it. New `normalize_build_location()` forces
  `build_location=local` in the live `build.conf`, called from `refresh_paths()` **and**
  at app startup (`kiro-iso-builder.py`) — so a user who jumps Pre-flight → Build,
  skipping Configure, still builds into the chosen folder rather than silently into `~`.
- **`preflight_gui.py`** — the location picker is now a prominent "Where should Kiro
  build?" card at the top of the screen, above the checks, with a one-line explainer.
- **`configure_gui.py`** — removed the Build-location dropdown, its hint, the `LOCATION`
  constant, `_update_location_hint()`, and the `build_location` default.
- **`host_checks.py`** — `check_disk()` now measures free space on the filesystem that
  holds the chosen build folder (e.g. `/DATA`), not always `$HOME`.
- **`build_gui.py`** — the build summary reports the resolved **Build folder** instead of
  the now-always-`local` knob.

### What Changed — remove build folder by default

Flipped the **"Remove build folder after build"** default from `no` to `yes`. The build
already wipes and recreates the work dir at the start of every run
(`prepare_build_tree` → `remove_buildfolder yes`), so keeping it bought nothing but a
lingering **root-owned** `kiro-build` that tripped the leftover-folder pre-flight warning
and the keep/delete prompts (the loop cyberagency hit on #39). Removing it after each
build leaves a clean state with no build-speed cost. The toggle stays in Advanced for
anyone who wants to inspect the tree. Changed in the GUI `DEFAULTS` here and in the
canonical `build.conf.defaults` seed in `kiro-iso` / `kiro-iso-next`.

### What Changed — clone wording

Reworded the user-facing strings that called the `kiro-iso` build-scripts checkout a
"repo". On the Pre-flight screen it sat right next to the **Chaotic-AUR repo** and
**CachyOS repo** rows (real pacman repositories), so users read it as another pacman
repo when it's actually a git clone of the build profile. Raised by cyberagency on
Discussions #39.

- Pre-flight check row title `kiro-iso repo` → **`kiro-iso (git clone)`**, now visibly
  distinct from the pacman-repo rows.
- Detail / status / error strings across the Pre-flight, Configure, Packages and Build
  screens now say "clone" instead of "repo" when referring to the kiro-iso checkout.

### Technical Details

All labels interpolate `fn.REPO_NAME` (`kiro-iso`, or `kiro-iso-next` in dev mode), so the
wording stays correct in both modes. Internal docstrings/comments that say "kiro-iso repo"
were left as-is — it *is* a git repository; the fix is purely about the user-facing
conflation with pacman repos.

### What Changed — grouped Pre-flight checks

The Pre-flight screen was one flat list of ~14 rows mixing build sources, dependencies
and host/workspace housekeeping. Grouped them under section headers — **Build sources**
(kiro-iso clone, up-to-date), **Dependencies** (polkit, archiso, grub, Chaotic-AUR,
CachyOS, kernels), **Host & workspace** (not-root, Arch-based, disk space, stale build
mounts, leftover build folder, NVIDIA) — so the disk/mounts/leftover housekeeping reads
as its own group instead of interleaved with dependency checks. Raised by cyberagency on
Discussions #39 (point 2). Checks themselves are unchanged; only display order/headers.

- Added a `section` field to each entry in `CHECKS`; `run_all()` carries it through.
- `PreflightScreen._populate` inserts a non-selectable header row when the section
  changes; new `_build_header()` renders it with a `.section-header` CSS class.

### What Changed — Build screen states output paths

The Build screen never said where output lands; the resolved `kiro-build` / `kiro-Out`
paths were only hinted on Configure. Added an explicit, selectable two-line label under the
Build subtitle — **Work dir:** and **ISO output:** — refreshed on every show so it tracks
the `build_location` chosen on Configure. Raised by cyberagency on Discussions #39 (point 3,
paths). The clone path stays on Pre-flight where it's picked.

- New `BuildScreen._show_paths()` reads `fn.build_folder()` / `fn.out_folder()` and renders
  the two paths (falls back to a "set the clone path on Pre-flight" note when unresolved);
  called from `on_show()`.

### Files Modified

- host_checks.py, configure_gui.py, build_gui.py, packages_gui.py, kiro-iso-builder.py,
  functions.py, preflight_gui.py, style.css

## 2026-06-07 — Initial GTK4 app

First working version of the Kiro ISO Builder: a GTK4 (ATT-style, plain Gtk4 — no
libadwaita) front-end that drives `kiro-iso/build-scripts/build-the-iso.sh` rather than
reimplementing it.

### Window can be shrunk again

- **Fixed: the window couldn't be dragged narrower — the real blocker was the Done
  screen's button bar.** Eight buttons in a single non-wrapping `Gtk.Box` summed to a
  ~1086px minimum width; because the `Gtk.Stack` sizes to its widest page, that pinned
  the whole window (`set_default_size` only sets the *initial* size, never the floor).
  Replaced the `Gtk.Box` with a `Gtk.FlowBox` (`min_children_per_line=1`) so the buttons
  reflow onto multiple rows as the window narrows. Measured via a throwaway
  `widget.measure()` harness: the Done floor dropped **1086 → 189px**; the window minimum
  is now governed by the Configure form (~575px) at roughly **~760px** total.
- **Long labels now wrap.** A GTK4 `Gtk.Label` without `wrap=True` requests its full
  single-line text as its *minimum* width. Added `wrap=True` (with `max_width_chars=70`
  on the static subtitles) to the long labels that lacked it — Pre-flight subtitle,
  Configure subtitle / `_labelled` field labels / kernel & status labels, Packages status —
  so each screen's own floor drops and the text reflows instead of forcing a single line.
- **Packages subtitle split into two lines** at the `ISO.` boundary for readability
  (one wrapping label became two stacked labels in a vertical box).
- Set the initial window width to 850px — wide enough that the Packages screen's two-line
  subtitle reads as one full sentence per line at startup; the window can still be dragged
  down to its ~760px minimum.

### What Changed

- **Four-screen wizard** (StackSidebar + Stack, ATT look): Pre-flight → Configure → Build → Done.
- **Pre-flight panel** — 11 host checks with one-click fixes that reuse `host-prep.sh`
  (`ensure_package`, `setup_chaotic`, `setup_cachyos`) so a GUI-fixed host equals a
  CLI-prepared one. Checks: repo present, not-root, Arch-based, polkit agent, `archiso`,
  `grub`, Chaotic, CachyOS, disk space, kernel tokens, NVIDIA choice.
- **Configure screen** — reads/writes the shared `build.conf` (`nvidia_driver`, `kernel`,
  `bump_version`, plus advanced knobs). No sed-editing of the build script. The kernel is
  chosen via two dropdowns — **First kernel** (boots the live ISO) and an optional **Second
  kernel** (`none` collapses to a single-kernel build). A **Detect available kernels** button
  loads the real list from the host via the shared `list-kernels.sh` (same filter the build
  uses — only kernels that have a matching `-headers`, no false positives), falling back to a
  curated list. Headers are not a separate choice: the build installs `<kernel>-headers`
  automatically for every selected kernel (required for the DKMS drivers).
- **Packages screen** (new wizard step between Configure and Build) — lists the ISO's
  **TIER 3** (user-changeable / optional) packages from `packages.x86_64`, grouped by category,
  reusing ATT's "streamline" pattern: category-level select-all (tri-state), per-package
  checkboxes, and a search filter. Unticked packages are written to `package-selection.conf`,
  which the build comments out — TIER 1/2 are never shown, so nothing here can break the build.
  **Save profile / Import profile** (also from streamline) export the current exclusion set to a
  file and load it back, so the same package set can be reused for a later rebuild. Profiles live
  in `~/.config/kiro-iso-builder/profiles/`, created at startup (ATT-style `ensure_app_dirs()`).
- **Persistent Quit button** in the window's bottom-right footer, on every screen.
- **Reset to defaults** button on the Configure screen — restores every knob to its shipped
  default (review, then Save to persist; shares one code path with the normal load).
- **Build progress** maps `Phase N` log lines to the bar; the total is auto-derived from the
  build script (12 phases today) so it never shows "Phase 11 / 9" again.
- **Build screen** — runs the build under a **PTY** so its internal `sudo` gets a tty and
  prompts once (answered via a GTK password dialog), then streams a live log and maps
  `Phase N` lines to a progress bar. Stoppable. An **input box** lets the user answer any
  prompt the build raises (e.g. mkarchiso/pacman's `[Y/n]`) by writing to the PTY master, and
  log output is **ANSI-stripped** so terminal colour codes don't clutter the view. The PTY is
  given a real window size (`TIOCSWINSZ`) and in-place progress bars (carriage-return redraws)
  collapse to their final state, so a big package no longer floods the log with hundreds of
  identical lines.
- **Build robustness fixes** — the PTY runner now exports `TERM=xterm-256color` so the build's
  `tput` calls don't abort with "No value for $TERM" when the app is launched from a desktop
  menu (where `TERM` is unset). The kernel pre-flight check now distinguishes "kiro-iso repo not
  yet present", `kernel=ask` (chosen at build time), and "no kernel set in build.conf" (a real
  WARN) instead of collapsing them all to a single misleading message.
- **Done screen** — open `~/kiro-Out`, show checksums, and test-boot the ISO in **QEMU or
  VirtualBox**. Both create a throwaway **UEFI** VM (OVMF / `--firmware efi`, not legacy BIOS)
  with a **50 GB disk** so the Calamares installer has a target. Boot order is **disk-first, CD
  fallback** (QEMU `-boot order=cd`, VirtualBox `--boot1 disk --boot2 dvd`) so an empty disk boots
  the ISO installer but the post-install reboot boots the installed system instead of looping the
  ISO. Both **overwrite** a single reusable test VM/disk (`kiro-iso-builder-test`) — fresh every
  run, no clutter. When a
  hypervisor is missing the button becomes **Install QEMU** / **Install VirtualBox** (pkexec) and
  flips back to Test once installed; the VirtualBox install (adapted from Erik's script) pulls
  `virtualbox` + `virtualbox-host-dkms`, the `-headers` for every installed kernel, loads and
  persists the modules, and adds the user to `vboxusers`.
- **Stale-mount fail-safe** — stopping a build halfway used to leave mkarchiso's bind-mounts
  (`dev/proc/sys/run/tmp/pts/shm/efivars`) live under the work dir, which blocks the next build,
  jams the file manager, and can freeze the host (it did — hard reboot). Now: (1) the **Build
  screen** runs a cleanup after any abnormal exit (Stop **or** failure) — it first checks for
  leftover mounts as the user (no prompt) and only `pkexec`-unmounts if some remain, re-arming
  **Start** only once clean; (2) a new **Pre-flight check** ("Stale build mounts") surfaces
  leftovers from an earlier crash with a one-click Fix; (3) `build-the-iso.sh` now unmounts on
  any early exit via an `EXIT` trap (the net — also covers a `set -e` build failure), with
  `INT`/`TERM` traps on top so a `Ctrl-C`/`kill` (CLI or the GUI's Stop) cleans up immediately.
  Backed by
  a new self-contained `kiro-iso/build-scripts/unmount-build.sh` (`check` = read-only detect,
  `clean` = unmount) that derives the work dir the same way the build does — one source of truth
  shared by the Stop handler, the pre-flight check, and the CLI.
- **build.conf is now a gitignored working copy** — the kiro-iso repo ships a tracked
  `build.conf.defaults` and gitignores the live `build.conf`. `ensure_build_conf()` seeds it from
  the defaults at app startup and after a clone (`refresh_paths`), so the GUI always has a real
  config to read/write while the user's local build tweaks can never be committed/pushed back to
  the repo.
- **Shareable build profiles** — a build can now be saved as a named, shareable
  `*.kiroprofile` that captures the **ISO-identity settings** (`desktop`, `kernel`,
  `nvidia_driver`) **plus** the removed-package set, so someone else can reproduce the
  same ISO recipe. **Save build profile…** lives on the Done screen (after a build),
  **Import build profile…** on the Configure screen (it populates the settings controls
  and writes `package-selection.conf`, so the Packages screen reflects it — then Save &
  Continue). Host/workflow knobs (`build_location`, `clean_pacman_cache`,
  `remove_build_folder`, `bump_version`) are deliberately **not** captured — they're
  about the builder's machine, not the ISO. The file records the recipe, not a
  byte-identical image (Kiro is rolling). The pre-existing package-only Save/Import
  buttons were relabelled **Save/Import package list…** to distinguish them.
- **Choose where the kiro-iso repo lives** — the Pre-flight screen now shows a
  **kiro-iso location** row with a **Browse…** button (instead of the old hardcoded
  `~/kiro-iso`). Browsing to a folder that already holds a clone points the app there;
  browsing to a new folder while a clone exists elsewhere offers to **move** it there
  (confirmation dialog showing from → to, run off the UI thread); browsing to a new folder
  with no clone anywhere remembers the spot so the clone fix populates it. The choice is
  persisted to `~/.config/kiro-iso-builder/repo_path` and tried first by repo discovery, so
  it survives a relaunch. Distinct from the `build_location` knob (which only moves
  `kiro-build`/`kiro-Out`).
- **Keep the kiro-iso clone up to date** — a new Pre-flight check **"kiro-iso up to date"**
  fetches and reports how many commits the clone is behind origin (offline → graceful WARN, no
  button), so users don't build from stale scripts/package lists. Its **Update** fix
  fast-forwards a clean tree (`git pull --ff-only`); when the tree is dirty from a previous build
  (the version bump seds tracked files), it offers a confirmed reset to the latest that **keeps
  the user's package selection** (backed up around `git reset --hard`; `build.conf` is gitignored
  so it survives on its own). Update is **excluded from Fix-all** — it's a deliberate action, not
  an unattended host-prep step.
- **Build-location hint** — the Configure screen's Build location dropdown now shows, live, where
  `kiro-build`/`kiro-Out` will actually land (`local → <repo-parent> (next to the repo)`,
  `home → <home> (your home folder)`), so it's clear the build folders sit *beside* the repo, not
  inside it.
- **Per-build log folder** — every build now writes `~/.config/kiro-iso-builder/logs/<timestamp>/`
  capturing everything needed to diagnose it afterwards: `build.log` (full output), `build.conf`
  (the settings used — nvidia_driver, kernel, …), `package-selection.conf` (exclusions), the
  **final post-sed `packages.x86_64`** from the build tree (shows exactly which NVIDIA variant
  shipped), and `summary.txt` (timestamp, duration, exit code, ISO name + size + checksums, host +
  archiso version, SUCCESS/FAILED). A Done-screen **"Open build log"** button opens the latest one.
  Prompted by a 390xx install failure where it wasn't clear what the ISO was actually built with.

- **Confirm-gated removal of the root-owned build folder** — after a stopped/failed build the
  app already unmounts the stale mounts (automatic, non-destructive). It now also offers to
  **remove the leftover `kiro-build` work dir** — but **never automatically**: mkarchiso runs its
  chroot as root, so the folder is root-owned and can't be deleted from a file manager, yet
  deleting from the user's home demands an explicit OK. So a `Gtk.AlertDialog` (message + **exact
  path** + size) asks first, **defaults to "Keep"**, and only an explicit **Remove** runs the
  `pkexec` cleanup (unmount via `unmount-build.sh clean`, then `rm -rf` the resolved
  `build_folder()` — never a broader/user-typed path). A pre-flight **"Leftover build folder"**
  check surfaces one from a previous session with the same confirmed fix; it's excluded from
  Fix-all (deliberate, confirm-only — like Update).
- **VirtualBox post-install guidance** — after installing VirtualBox from the Done screen, the
  note now says to **reboot** (a log-out isn't enough — the host kernel modules must load) and to
  **enable virtualization in the motherboard/BIOS-UEFI** (Intel VT-x / AMD-V / SVM), without which
  VirtualBox can't run VMs.

- **"Open folder" opens a real file manager** — the Done screen's *Open output folder* / *Open
  build log* (and any `open_path`) went through `xdg-open`, which obeys the `inode/directory` MIME
  default; on a host where that's bound to a disk-usage analyzer (e.g. baobab) it opened the wrong
  app. `open_path` now uses the freedesktop `org.freedesktop.FileManager1` D-Bus interface
  (`ShowFolders`) so it always lands in a file manager (Thunar/Nemo/Nautilus/…), falling back to a
  known FM binary, then `xdg-open`.

### Technical Details

- **Privilege model:** app runs as the normal user (never root). Fixes elevate via
  `pkexec bash host-prep-run.sh <fn>`; the build runs as the user and authenticates its own
  `sudo` inside the PTY. Wayland-safe — no root-owned GUI ever touches the display.
- **Portable:** no hardcoded paths/users; repo discovery via `KIRO_ISO_DIR`, sibling clone,
  `~/kiro-iso`, or `/usr/share`; Arch detection via `os-release` `ID`/`ID_LIKE`.
- **Pairs with kiro-iso changes:** the build config block was extracted into
  `build-scripts/build.conf`, and a thin `host-prep-run.sh` dispatcher was added so the GUI
  can invoke a single host-prep function in isolation.

### Files

- `kiro-iso-builder.py` (entry/Application/Window), `functions.py` (runners + config bridge),
  `host_checks.py`, `preflight_gui.py`, `configure_gui.py`, `build_gui.py`, `done_gui.py`,
  `style.css`, `kiro-iso-builder.desktop`, `README.md`.
- Stale-mount fail-safe: `functions.py` (`unmount_build_script`, `stale_mounts_present`,
  `run_cleanup_mounts`), `build_gui.py` (cleanup-on-abnormal-exit), `host_checks.py`
  (`check_stale_mounts`), `preflight_gui.py` (`unmount` fix). Pairs with new
  `kiro-iso/build-scripts/unmount-build.sh` + `INT`/`TERM` trap in `build-the-iso.sh`.
- build.conf seeding: `functions.py` (`build_conf_defaults_path`, `ensure_build_conf`,
  seed in `refresh_paths`), `kiro-iso-builder.py` (seed at startup). Pairs with
  `kiro-iso`'s gitignored `build.conf` + tracked `build.conf.defaults`.
- Build profiles: `functions.py` (`write_build_profile`/`read_build_profile`,
  `PROFILE_SETTINGS_KEYS`), `done_gui.py` (Save), `configure_gui.py` (Import),
  `packages_gui.py` (relabel).
- Repo-location chooser: `functions.py` (`default_repo_dir`, `saved_repo_path`,
  `save_repo_path`, `resolve_repo_dir`, discovery order), `host_checks.py`
  (`clone_cmd(dest)`), `preflight_gui.py` (Browse row + clone-fix persistence + move).
- Repo freshness/Update: `functions.py` (`repo_dir`, `git_fetch`, `commits_behind`,
  `repo_is_dirty`, `git_pull_ff_argv`, `git_force_update_argv`), `host_checks.py`
  (`check_repo_uptodate`), `preflight_gui.py` (Update fix + Fix-all exclusion).
