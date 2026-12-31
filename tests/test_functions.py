"""Unit tests for the package logic in functions.py (no pacman, no network, no GUI)."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import fixture  # noqa: E402
import functions as fn  # noqa: E402


class CloneLocation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        env = {k: v for k, v in os.environ.items() if k != "KIRO_ISO_DIR"}
        for patch in (mock.patch.object(fn, "CONFIG_DIR", self.home / ".config"),
                      mock.patch.object(fn, "BUILD_SCRIPTS", None),
                      mock.patch.object(fn.Path, "home", return_value=self.home),
                      mock.patch.dict(os.environ, env, clear=True)):
            patch.start()
            self.addCleanup(patch.stop)
        self.default = self._clone(self.home / fn.REPO_NAME)

    def _clone(self, repo):
        scripts = repo / "build-scripts"
        scripts.mkdir(parents=True)
        (scripts / "build-the-iso.sh").touch()
        return scripts

    def test_default_clone_found_when_nothing_picked(self):
        self.assertEqual(fn.find_build_scripts(), self.default)

    def test_picked_empty_folder_wins_over_the_default_clone(self):
        picked = self.home / "kiro-out"
        picked.mkdir()
        fn.save_repo_path(fn.resolve_repo_dir(picked))
        self.assertIsNone(fn.find_build_scripts())
        self.assertEqual(fn.build_base_dir(), picked)
        self.assertEqual(self._clone(picked / fn.REPO_NAME), fn.find_build_scripts())


class PackageLogic(unittest.TestCase):
    def setUp(self):
        self.tmp, bs = fixture.make_repo()
        fixture.install(fn, bs)
        self.editions = ["xfce", "qtile"]

    def tearDown(self):
        self.tmp.cleanup()

    # ── parsers ──
    def test_tiers_split_at_tier2_and_stop_at_tier3(self):
        tier1, tier2 = fn.read_tiers()
        self.assertEqual(tier1, ["base", "linux"])
        self.assertEqual(tier2, ["archlinux-tweak-tool", "font-y"])
        self.assertEqual(fn.read_core(), tier1 + tier2)

    def test_tier3_categories(self):
        self.assertEqual(fn.read_tier3(), [("Utilities", ["bat", "babl", "flameshot-git", "gimp"]),
                                           ("Fonts and groups", ["foo", "mygroup"])])

    def test_optional_sections_only_for_ticked_editions(self):
        self.assertEqual(fn.read_edition_optional(["xfce"]),
                         [("XFCE extras (xfce4-goodies)", ["mousepad", "ristretto"])])
        self.assertEqual(fn.read_edition_optional(["qtile"]), [])

    def test_package_rows_one_row_per_package(self):
        pf = fn.packages_file()
        pf.write_text(pf.read_text().replace("### Utilities\n", "### Utilities\nristretto\n", 1))
        rows = fn.package_rows(["xfce"])
        self.assertEqual(rows[0], ("XFCE extras (xfce4-goodies)", ["mousepad"]), "ristretto keeps its TIER 3 row")
        names = [p for _c, pkgs in rows for p in pkgs]
        self.assertEqual(len(names), len(set(names)))

    def test_edition_fixed_lines(self):
        fixed = fn.read_edition_fixed(self.editions)
        self.assertEqual(fixed["xfce"], ["xfwm4", "thunar"], "optional mousepad/ristretto are not fixed")
        self.assertEqual(fixed["qtile"], ["kiro-qtile", "thunar"])
        self.assertNotIn("xfce", fn.read_edition_fixed(["qtile"]))

    def test_shipped_names_reasons(self):
        names = fn._shipped_names({"gimp", "mousepad"}, self.editions)
        self.assertNotIn("gimp", names)
        self.assertNotIn("mousepad", names, "an unticked optional edition package must not ship")
        self.assertEqual(names["ristretto"], "listed by the xfce edition")
        self.assertEqual(names["kiro-qtile"], "listed by the qtile edition")
        self.assertNotIn("krita", names, "an add-on that isn't ticked must not ship")

    def test_ticked_addon_ships(self):
        fn.write_additions({"krita"})
        self.assertEqual(fn._shipped_names(set(), [])["krita"], "part of the krita add-on")

    # ── kept_packages ──
    def test_kept_reasons(self):
        kept = fn.kept_packages({"bat", "gimp", "tool-a", "flameshot-git", "mousepad", "thunar"}, self.editions)
        self.assertEqual(kept["bat"], "required by archlinux-tweak-tool")
        self.assertEqual(kept["tool-a"], "part of the mygroup group")
        self.assertEqual(kept["flameshot-git"], "flameshot ships instead (required by kiro-qtile)")
        self.assertEqual(kept["thunar"], "listed by the xfce edition", "fixed edition lines still ship")
        self.assertNotIn("gimp", kept)
        self.assertNotIn("mousepad", kept)

    def test_nothing_excluded_nothing_kept(self):
        self.assertEqual(fn.kept_packages(set(), self.editions), {})

    def test_selected_provider_satisfies_virtual_dependency(self):
        parent = fn._resolve(fn._shipped_names(set(), self.editions), set(), fn._SYNC_DB, fn._GROUPS)
        self.assertIn("font-y", parent)
        self.assertNotIn("font-x", parent, "font-y already provides ttf-font")

    def test_real_package_wins_over_group(self):
        fn._GROUPS["bat"] = "bat"
        parent = fn._resolve({"bat": ""}, set(), fn._SYNC_DB, fn._GROUPS)
        self.assertEqual(parent["bat"], "")

    def test_always_shipped_rows(self):
        rows = [p for _c, ps in fn.read_edition_optional(self.editions) + fn.read_tier3() for p in ps]
        hidden = fn.always_shipped(rows, self.editions)
        self.assertEqual(hidden["bat"], "required by archlinux-tweak-tool", "core needs it")
        self.assertIn("flameshot-git", hidden, "kiro-qtile pulls the flameshot variant in")
        self.assertNotIn("gimp", hidden)
        self.assertNotIn("mousepad", hidden, "an optional edition package is removable")
        self.assertNotIn("flameshot-git", fn.always_shipped(rows, ["xfce"]), "without qtile it is removable")
        self.assertNotIn("babl", hidden, "only gimp, another row, brings it back")

    def test_reported_kept_skips_always_shipped(self):
        kept = fn.reported_kept({"bat", "babl"}, self.editions)
        self.assertEqual(kept, {"babl": "required by gimp"})

    def test_reported_kept_skips_stale_exclude(self):
        # Like python-pywal after the pywal16 swap: no row any more, but a shipped package provides it.
        self.assertEqual(fn.kept_packages({"ttf-font"}, self.editions),
                         {"ttf-font": "font-y ships instead (listed elsewhere in packages.x86_64)"})
        self.assertEqual(fn.reported_kept({"ttf-font"}, self.editions), {})

    # ── summary ──
    def test_summary_sections(self):
        s = fn.build_summary({"bat", "babl", "mousepad"}, self.editions)
        self.assertEqual(s["removed"], ["mousepad"])
        self.assertEqual(s["kept"], {"babl": "required by gimp"},
                         "bat always ships (core needs it), so a stale exclusion of it is not reported")
        self.assertEqual(s["frozen"], ["base", "linux"])
        self.assertIn("qtile", s["pulled_in"])
        self.assertIn("python-x", s["pulled_in"])
        self.assertNotIn("babl", s["pulled_in"], "babl is a row of its own, not a pulled-in dependency")
        self.assertNotIn("font-y", s["pulled_in"], "core packages are never 'pulled in'")
        self.assertEqual(s["blocks"]["xfce edition"], ["xfwm4", "thunar", "ristretto"])
        self.assertEqual(s["settings"]["Default session"], "xfce")

    def test_summary_merges_addon_families(self):
        blocks = {"plasma edition": ["konsole"], "kiro-plasma-sweet add-on": ["kiro-plasma-sweet"],
                  "kiro-plasma-nord add-on": ["kiro-plasma-nord"],
                  "surfn-plasma-flow add-on": ["surfn-plasma-flow-git"],
                  "surfn-plasma-light-icons add-on": ["surfn-plasma-light-icons-git"], "krita add-on": ["krita"]}
        self.assertEqual(fn._merge_addon_families(blocks), {
            "plasma edition": ["konsole"],
            "kiro-plasma add-ons": ["kiro-plasma-sweet", "kiro-plasma-nord"],
            "surfn-plasma add-ons": ["surfn-plasma-flow-git", "surfn-plasma-light-icons-git"],
            "krita add-on": ["krita"],
        })

    def test_summary_swaps_canonical_kernel_for_selected(self):
        tier1 = ["base", "linux-cachyos", "grub", "linux-cachyos-headers"]
        self.assertEqual(fn._with_selected_kernels(tier1, "linux"), ["base", "linux", "grub", "linux-headers"])
        self.assertEqual(fn._with_selected_kernels(tier1, "linux linux-zen"),
                         ["base", "linux", "linux-zen", "grub", "linux-headers", "linux-zen-headers"])
        self.assertEqual(fn._with_selected_kernels(tier1, "linux-cachyos"), tier1)
        self.assertEqual(fn._with_selected_kernels(tier1, "ask"), tier1)
        self.assertEqual(fn._with_selected_kernels(["linux-cachyos-headers"], "linux"), ["linux-headers"],
                         "a headers line on its own is swapped too (pulled-in deps resolve from it)")

    # ── ISO size estimate ──
    def test_estimate_drops_by_the_excluded_package(self):
        estimate, full = fn.iso_size_estimate({"gimp"}, self.editions)
        # gimp goes; its dependency babl stays, being a ticked TIER 3 line of its own.
        self.assertEqual(full - estimate, round(fn._SFS_RATIO * 1024 ** 3))
        self.assertEqual(fn.iso_size_estimate(set(), self.editions), (full, full))

    def test_estimate_adds_a_kernel_overhead_per_booting_kernel(self):
        one = fn.iso_size_estimate(set(), self.editions)[0]
        fn.set_conf("kernel", "linux linux-zen")
        fn._SIZES["linux-zen"] = 0
        self.assertEqual(fn.iso_size_estimate(set(), self.editions)[0] - one, fn._PER_KERNEL)

    def test_nvidia_driver_choice_replaces_the_listed_set(self):
        listed = {"nvidia-open-dkms": "", "nvidia-utils": "", "nvidia-settings": "", "libva-nvidia-driver": "",
                  "mesa": ""}
        self.assertEqual(set(fn._with_selected_nvidia(listed, "none")), {"mesa"},
                         "a build without NVIDIA must not count nvidia-utils (1 GB installed)")
        self.assertEqual(set(fn._with_selected_nvidia(listed, "580xx")),
                         {"mesa", "nvidia-580xx-dkms", "nvidia-580xx-utils", "nvidia-580xx-settings",
                          "libva-nvidia-driver"})
        self.assertNotIn("libva-nvidia-driver", fn._with_selected_nvidia(listed, "390xx"))
        self.assertEqual(fn._with_selected_nvidia(listed, "open"), listed)
        self.assertEqual(fn._with_selected_nvidia(listed, "something-new"), listed, "unknown driver: list as is")

    def test_estimate_follows_the_nvidia_driver(self):
        fn.set_conf("nvidia_driver", "none")
        self.assertFalse(any(n.startswith("nvidia") for n in fn._shipped_names(set(), self.editions)))

    def test_repo_prefixed_name_gets_a_size(self):
        self.assertEqual(fn._installed_bytes(["cachyos/gimp"]), 1024 ** 3)

    def test_size_text_names_the_saving_only_when_there_is_one(self):
        self.assertNotIn("less", fn.iso_size_text(6_800_000_000, 6_800_000_000))
        self.assertIn("6.8 GB (0.9 GB less", fn.iso_size_text(6_800_000_000, 7_700_000_000))

    def test_summary_html_is_escaped_and_complete(self):
        fn.set_conf("default_session", "<script>x</script>")
        s = fn.build_summary({"babl"}, self.editions)
        path = fn.write_summary_html(s, Path(self.tmp.name) / "out" / "summary.html")
        text = path.read_text()
        self.assertTrue(text.startswith("<!doctype html>"))
        self.assertNotIn("<script>x</script>", text)
        self.assertIn("&lt;script&gt;x&lt;/script&gt;", text)
        for heading in ('<span data-l="en">Removed</span>', '<span data-l="en">Comes back anyway</span>',
                        '<span data-l="en">Pulled in by your choices</span>', '<span data-l="en">Frozen, TIER 1</span>'):
            self.assertIn(heading, text)
        self.assertIn("</span> (1)</h2>", text, "the count sits outside the translated heading")

    def test_summary_html_carries_every_language(self):
        text = fn._summary_html(fn.build_summary(set(), self.editions))
        self.assertIn('<details class="lang">', text)
        for code in fn.kib_i18n.available():
            self.assertIn(f'data-set="{code}"', text)
        self.assertIn('<span data-l="nl" hidden>Niets verwijderd.</span>', text,
                      "other languages ship hidden; the switch shows them")

    def test_summary_default_name_is_timestamped(self):
        path = fn.write_summary_html(fn.build_summary(set(), self.editions))
        self.assertEqual(path.parent, fn.CONFIG_DIR)
        self.assertRegex(path.name, r"^build-summary-\d{4}-\d{2}-\d{2}-\d{4}\.html$")

    # ── selection file ──
    def test_exclude_file_round_trip(self):
        fn.write_excludes({"gimp", "mousepad"})
        self.assertEqual(fn.read_excludes(), {"gimp", "mousepad"})
        self.assertTrue(fn.package_selection_path().read_text().startswith("# Optional packages to EXCLUDE"))


class LeanChoice(unittest.TestCase):
    """The Lean choice on Configure and the low build priority."""

    def setUp(self):
        self.tmp, bs = fixture.make_repo()
        fixture.install(fn, bs)

    def tearDown(self):
        self.tmp.cleanup()

    def test_lean_drops_optional_packages_only(self):
        lean = fn.lean_excludes(["xfce"])
        self.assertIn("gimp", lean)
        for kept in ("bat", "base", "archlinux-tweak-tool", "mousepad"):
            self.assertNotIn(kept, lean)

    def test_japanese_font_stays_for_the_chadwm_bars(self):
        font = "adobe-source-han-sans-jp-fonts"
        with mock.patch.object(fn, "read_tier3", return_value=[("Fonts", [font, "ttf-roboto"])]):
            self.assertEqual(fn.lean_excludes(["xfce"]), {font, "ttf-roboto"})
            for editions in (["chadwm"], ["ohmychadwm"], ["xfce", "chadwm"]):
                self.assertEqual(fn.lean_excludes(editions), {"ttf-roboto"})

    def test_choice_is_applied_once(self):
        import configure_gui

        class Drop:
            selected = 2

            def get_selected(self):
                return self.selected

            def set_selected(self, n):
                self.selected = n

        screen = type("S", (), {})()
        screen.package_choice = Drop()
        configure_gui.ConfigureScreen._apply_package_choice(screen, ["xfce"])
        self.assertEqual(fn.read_excludes(), fn.lean_excludes(["xfce"]))
        fn.write_excludes({"foo"})
        configure_gui.ConfigureScreen._apply_package_choice(screen, ["xfce"])
        self.assertEqual(fn.read_excludes(), {"foo"}, "a second save keeps the user's own changes")
        screen.package_choice.selected = 1
        configure_gui.ConfigureScreen._apply_package_choice(screen, ["xfce"])
        self.assertEqual(fn.read_excludes(), set())

    def test_build_runs_at_idle_policy_through_children(self):
        import os
        import subprocess

        ask = "import os; print(os.sched_getscheduler(0))"
        out = subprocess.run(fn.low_priority(["bash", "-c", f"setsid -w python3 -c '{ask}'"]),
                             capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), str(os.SCHED_IDLE))


class ForceUpdateKeepsChoices(unittest.TestCase):
    """The dirty-tree update resets the clone but keeps the selection and add-on files."""

    def test_reset_keeps_selection_and_additions(self):
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            def git(*args, cwd):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd,
                               check=True, capture_output=True)

            origin, clone = Path(tmp) / "origin", Path(tmp) / "clone"
            origin.mkdir()
            git("init", "-q", "-b", "main", cwd=origin)
            for name in ("package-selection.conf", "package-additions.conf", "other"):
                (origin / name).write_text("upstream\n")
            git("add", ".", cwd=origin)
            git("commit", "-qm", "one", cwd=origin)
            git("clone", "-q", str(origin), str(clone), cwd=tmp)
            (origin / "other").write_text("newer\n")
            git("commit", "-qam", "two", cwd=origin)
            for name in ("package-selection.conf", "package-additions.conf", "other"):
                (clone / name).write_text("mine\n")
            argv = fn.git_force_update_argv(clone, [clone / "package-selection.conf", clone / "package-additions.conf"])
            subprocess.run(argv, check=True, capture_output=True)
            self.assertEqual((clone / "package-selection.conf").read_text(), "mine\n")
            self.assertEqual((clone / "package-additions.conf").read_text(), "mine\n")
            self.assertEqual((clone / "other").read_text(), "newer\n", "everything else is reset to upstream")


class PackagesScreenExcludes(unittest.TestCase):
    """_excludes() keeps saved exclusions for rows that aren't on screen."""

    def setUp(self):
        self.tmp, bs = fixture.make_repo()
        fixture.install(fn, bs)

    def tearDown(self):
        self.tmp.cleanup()

    def test_hidden_exclusions_survive(self):
        import packages_gui

        class Row:
            def __init__(self, active):
                self.active = active

            def get_active(self):
                return self.active

        fn.write_excludes({"mousepad", "gimp"})
        screen = type("S", (), {})()
        # xfce unticked on Configure: mousepad has no row, gimp is shown and ticked again, bat unticked.
        screen.checks = [("gimp", Row(True)), ("bat", Row(False))]
        screen._hidden = {}
        self.assertEqual(packages_gui.PackagesScreen._excludes(screen), {"mousepad", "bat"})

    def test_hidden_rows_never_saved_as_unticked(self):
        import packages_gui

        class Row:
            def get_active(self):
                return False

        screen = type("S", (), {})()
        screen.checks = [("bat", Row()), ("gimp", Row())]
        screen._hidden = {"bat": "required by archlinux-tweak-tool"}
        self.assertEqual(packages_gui.PackagesScreen._excludes(screen), {"gimp"})


if __name__ == "__main__":
    unittest.main()
