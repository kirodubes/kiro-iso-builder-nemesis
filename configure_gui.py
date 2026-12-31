"""Configure screen — edits the knobs in build.conf (shared with the CLI)."""

import threading

import gi

import functions as fn

gi.require_version("Gtk", "4.0")
from gi.repository import Gio, GLib, Gtk  # noqa: E402
from kib_i18n import _, N_, ngettext  # noqa: E402

NVIDIA = ["open", "580xx", "470xx", "390xx", "none"]
# Curated (repo, kernel) fallback, used until Refresh runs (or if no repo DB).
KERNEL_FALLBACK = [
    ("chaotic-aur", "linux-cachyos"),
    ("extra", "linux-zen"),
    ("core", "linux"),
    ("core", "linux-lts"),
    ("extra", "linux-hardened"),
]
KERNELS = [name for _, name in KERNEL_FALLBACK]
# Source filter shown above the kernel dropdowns (tames the full repo list).
KERNEL_SOURCES = [N_("All"), N_("Official Arch"), N_("CachyOS"), N_("Chaotic")]
# Repos that count as "Official Arch" (everything cachyos-named is bucketed by
# name instead, since cachyos kernels are served from both cachyos and chaotic-aur).
OFFICIAL_REPOS = {"core", "extra", "multilib",
                  "core-testing", "extra-testing", "multilib-testing"}
NONE = "none"
# Editions that are full desktops (vs window managers) — splits the two blocks on
# the Configure screen. Anything not listed here is treated as a window manager.
DESKTOPS = {"xfce", "cinnamon", "plasma", "gnome", "mate", "budgie"}

# Shipped defaults for the GUI-exposed knobs (the values build.conf ships with).
DEFAULTS = {
    "nvidia_driver": "open",
    "kernel": "linux linux-lts",
    "editions": "xfce ohmychadwm",
    "default_session": "xfce",
    "bump_version": "yes",
    "clean_pacman_cache": "no",
    "remove_build_folder": "yes",
}


def _labelled(label, widget):
    box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    lbl = Gtk.Label(label=label, xalign=0, hexpand=True, wrap=True)
    lbl.add_css_class("row-title")
    box.append(lbl)
    widget.set_halign(Gtk.Align.END)
    widget.set_valign(Gtk.Align.CENTER)
    box.append(widget)
    return box


class ConfigureScreen:
    def __init__(self, window):
        self.window = window
        self._loaded = False

        self.widget = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        for m in ("set_margin_top", "set_margin_bottom", "set_margin_start", "set_margin_end"):
            getattr(self.widget, m)(18)

        title = Gtk.Label(label=_("Configure the build"), xalign=0)
        title.add_css_class("screen-title")
        self.widget.append(title)
        sub = Gtk.Label(label=_("These write straight to build.conf; the CLI uses the same file."),
                        xalign=0, wrap=True, max_width_chars=70)
        sub.add_css_class("dim-label")
        self.widget.append(sub)

        form = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        form.add_css_class("card")

        # Keep / Everything / Lean, in this order; see _apply_package_choice.
        self.package_choice = Gtk.DropDown.new_from_strings(
            [_("Keep my selection"), _("Everything"), _("Lean")])
        form.append(_labelled(_("Optional packages"), self.package_choice))
        lean_note = Gtk.Label(
            label=_("Lean keeps your desktop, Firefox, VLC, printing, Bluetooth and the basic tools, and leaves "
                    "the other optional packages out. You can still change every package on the next page."),
            xalign=0, wrap=True)
        lean_note.add_css_class("dim-label")
        form.append(lean_note)

        self.nvidia = Gtk.DropDown.new_from_strings(NVIDIA)
        form.append(_labelled(_("NVIDIA driver"), self.nvidia))
        nv_hint = Gtk.Label(
            label=_("AMD / Intel / a VM (no NVIDIA card)? Pick 'none': no NVIDIA driver is baked "
                    "in, and at boot choose the first entry, 'open source: AMD / Intel', which "
                    "blacklists NVIDIA. The other options bake that NVIDIA driver set."),
            xalign=0, wrap=True)
        nv_hint.add_css_class("dim-label")
        form.append(nv_hint)

        # Master (repo, kernel) list driving both dropdowns; replaced by Refresh.
        self._kernel_pairs = list(KERNEL_FALLBACK)
        self._kern_updating = False
        self.kernel_source = Gtk.DropDown.new_from_strings([_(source) for source in KERNEL_SOURCES])
        self.kernel_source.connect("notify::selected", self._on_kernel_source_changed)
        form.append(_labelled(_("Kernel source"), self.kernel_source))

        self.kernel1 = Gtk.DropDown()
        self.kernel2 = Gtk.DropDown()
        for dd in (self.kernel1, self.kernel2):
            dd.set_expression(Gtk.PropertyExpression.new(Gtk.StringObject, None, "string"))
            dd.set_enable_search(True)
        self._populate_kernels(KERNELS[0], NONE)
        form.append(_labelled(_("First kernel (boots the live ISO)"), self.kernel1))
        form.append(_labelled(_("Second kernel (optional)"), self.kernel2))

        detect_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.detect_btn = Gtk.Button(label=_("Refresh kernels"))
        self.detect_btn.connect("clicked", lambda _w: self._detect())
        detect_row.append(self.detect_btn)
        self.kernel_status = Gtk.Label(xalign=0, hexpand=True, wrap=True)
        self.kernel_status.add_css_class("dim-label")
        detect_row.append(self.kernel_status)
        form.append(detect_row)
        hint = Gtk.Label(
            label=_("The list includes every kernel offered by the repos that has matching -headers "
                    "(those headers are installed automatically for DKMS drivers). "
                    "Filter by source above, and type in a dropdown to search."),
            xalign=0, wrap=True)
        hint.add_css_class("dim-label")
        form.append(hint)

        # Opt-in row, shown only when [cachyos] is off: a few CachyOS flavors live
        # only in that repo (Kiro ships it disabled), so offer to enable it on demand.
        self.cachyos_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.cachyos_btn = Gtk.Button(label=_("Enable CachyOS repo"))
        self.cachyos_btn.add_css_class("suggested-action")
        self.cachyos_btn.connect("clicked", lambda _w: self._enable_cachyos())
        self.cachyos_row.append(self.cachyos_btn)
        self.cachyos_note = Gtk.Label(xalign=0, hexpand=True, wrap=True)
        self.cachyos_note.add_css_class("att-orange-note")
        self.cachyos_row.append(self.cachyos_note)
        self.cachyos_row.set_visible(False)
        form.append(self.cachyos_row)

        ed_title = Gtk.Label(label=_("Editions (desktops and window managers)"), xalign=0)
        ed_title.add_css_class("row-title")
        form.append(ed_title)
        # The "T": desktops in a horizontal row (top bar), window managers in a
        # vertical column (stem). Both feed the Default-session dropdown below.
        dt_lbl = Gtk.Label(label=_("Desktops"), xalign=0)
        dt_lbl.add_css_class("dim-label")
        form.append(dt_lbl)
        self.desktops_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        form.append(self.desktops_box)
        wm_lbl = Gtk.Label(label=_("Window managers"), xalign=0)
        wm_lbl.add_css_class("dim-label")
        form.append(wm_lbl)
        self.wms_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        form.append(self.wms_box)
        self.edition_checks = {}
        ed_note = Gtk.Label(
            label=_("Tick what you want; each becomes a session you can pick at the SDDM login "
                    "screen. Tick at least one."),
            xalign=0, wrap=True)
        ed_note.add_css_class("dim-label")
        form.append(ed_note)

        self.default_session = Gtk.DropDown()
        # The default session auto-follows the preferred edition (DE > ohmychadwm > first)
        # until the user picks a value themselves; _ds_updating distinguishes a programmatic
        # set from a real user pick so the override flag is only set by the latter.
        self._ds_user_override = False
        self._ds_updating = False
        self.default_session.connect("notify::selected", self._on_default_session_changed)
        form.append(_labelled(_("Default session (boots first)"), self.default_session))
        ds_note = Gtk.Label(
            label=_("Which ticked edition the live ISO logs into first."),
            xalign=0, wrap=True)
        ds_note.add_css_class("dim-label")
        form.append(ds_note)

        adv = Gtk.Expander(label=_("Advanced"))
        advbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.bump = Gtk.Switch(valign=Gtk.Align.CENTER)
        advbox.append(_labelled(_("Bump version before building"), self.bump))
        self.clean = Gtk.Switch(valign=Gtk.Align.CENTER)
        advbox.append(_labelled(_("Clean pacman cache"), self.clean))
        self.remove_build = Gtk.Switch(valign=Gtk.Align.CENTER)
        advbox.append(_labelled(_("Remove build folder after build"), self.remove_build))
        adv.set_child(advbox)
        form.append(adv)

        # Scroll the form so the screen's minimum height stays small. Without this
        # the tall card pins the whole window's minimum height (the Stack sizes to
        # its largest child), making the window ~1080px and unshrinkable by mouse.
        scroller = Gtk.ScrolledWindow(vexpand=True)
        scroller.set_child(form)
        self.widget.append(scroller)

        self.status = Gtk.Label(xalign=0, wrap=True)
        self.status.add_css_class("att-orange-note")
        self.widget.append(self.status)

        reset = Gtk.Button(label=_("Reset to defaults"))
        reset.connect("clicked", lambda _w: self._reset())
        import_prof = Gtk.Button(label=_("Import build profile…"))
        import_prof.connect("clicked", lambda _w: self._import_profile())
        back = Gtk.Button(label=_("← Back"))
        back.connect("clicked", lambda _w: self.window.navigate("preflight"))
        save = Gtk.Button(label=_("Save & Continue →"))
        save.add_css_class("suggested-action")
        save.connect("clicked", lambda _w: self._save())
        self.widget.append(fn.wrap_row([reset, import_prof], [back, save]))

    def on_show(self):
        # Load from build.conf only on the first successful visit; after that the
        # dropdowns hold the working state, so revisiting via the sidebar must not
        # clobber unsaved edits. Keep retrying while build.conf is still missing
        # (e.g. until Pre-flight clones the repo).
        if not self._loaded:
            self._load()

    def _load(self):
        if not fn.build_conf_path():
            self.status.set_text(_("build.conf not found; fix the clone on the Pre-flight screen."))
            self.widget.set_sensitive(False)
            return
        self.widget.set_sensitive(True)
        self._populate_editions()
        self._apply(fn.read_conf())
        self.window.update_edition_pages()  # reflect saved editions in the sidebar
        self.status.set_text("")
        self._loaded = True
        # Pull the full kernel list once the repo is present, so the dropdowns are
        # rich by default without a click; Refresh re-runs it after a repo sync.
        self._detect()

    def _populate_editions(self):
        """Build a checkbox per edition discovered in packages.x86_64 (EDITION-BLOCK
        markers), split into the Desktops row and the Window-managers column.
        Rebuilds only when the set changes (first load / after the clone)."""
        names = fn.list_editions()
        if list(self.edition_checks) == names:
            return
        for box in (self.desktops_box, self.wms_box):
            child = box.get_first_child()
            while child is not None:
                nxt = child.get_next_sibling()
                box.remove(child)
                child = nxt
        self.edition_checks = {}
        for name in names:
            cb = Gtk.CheckButton(label=name)
            cb.connect("toggled", lambda *_: self._on_edition_toggled())
            (self.desktops_box if name in DESKTOPS else self.wms_box).append(cb)
            self.edition_checks[name] = cb
        self._refresh_default_session_options()

    def _on_edition_toggled(self):
        # Ticking an edition both re-derives the default session and shows/hides that
        # edition's conditional extras page in the sidebar.
        self._refresh_default_session_options()
        self.window.update_edition_pages()

    @staticmethod
    def _preferred_default(ticked):
        """Sensible default session: a full desktop wins, else flagship ohmychadwm, else
        the first ticked edition. Mirrors apply_editions' fallback in build-the-iso.sh."""
        for name in ticked:
            if name in DESKTOPS:
                return name
        return "ohmychadwm" if "ohmychadwm" in ticked else ticked[0]

    def _on_default_session_changed(self, _dropdown, _param):
        if not self._ds_updating:
            self._ds_user_override = True

    def _set_default_session(self, items, current):
        """Set the default-session dropdown without it counting as a user override."""
        self._ds_updating = True
        self._set_options(self.default_session, items, current)
        self._ds_updating = False

    def _refresh_default_session_options(self):
        """Dropdown lists only the ticked editions. Auto-follow the preferred default
        (DE > ohmychadwm > first) so a freshly ticked desktop becomes the boot session;
        a value the user picked themselves is kept as long as it stays ticked."""
        ticked = [n for n, cb in self.edition_checks.items() if cb.get_active()]
        if not ticked:
            self._ds_updating = True
            self.default_session.set_model(Gtk.StringList.new([]))
            self._ds_updating = False
            return
        current = self._selected(self.default_session)
        if self._ds_user_override and current in ticked:
            target = current
        else:
            self._ds_user_override = False
            target = self._preferred_default(ticked)
        self._set_default_session(ticked, target)

    def _apply(self, conf):
        """Set every control from a {key: value} dict (build.conf or DEFAULTS)."""
        self._select(self.nvidia, NVIDIA, conf.get("nvidia_driver", "open"))

        tokens = [t for t in conf.get("kernel", "").split() if t != "ask"]
        first = tokens[0] if tokens else KERNELS[0]
        second = tokens[1] if len(tokens) > 1 else NONE
        # Ensure any saved kernel is in the master list so it stays selectable even
        # before Refresh runs (its source is inferred from its name when no repo).
        known = {n for _, n in self._kernel_pairs}
        for t in tokens:
            if t not in known:
                self._kernel_pairs.append(("", t))
                known.add(t)
        # Show the whole list so the saved pick is always visible, then select it.
        self._kern_updating = True
        self.kernel_source.set_selected(0)  # "All"
        self._kern_updating = False
        self._populate_kernels(first, second)

        sel = conf.get("editions", "xfce ohmychadwm").split()
        for name, cb in self.edition_checks.items():
            cb.set_active(name in sel)
        ticked = [n for n, cb in self.edition_checks.items() if cb.get_active()]
        ds = conf.get("default_session", "xfce")
        if ticked:
            has_desktop = any(t in DESKTOPS for t in ticked)
            # Honour a saved session if it's a desktop, or if there's no desktop to prefer;
            # otherwise a saved WM loses to a ticked desktop (the forgetful-user fix).
            if ds in ticked and (ds in DESKTOPS or not has_desktop):
                target = ds
            else:
                target = self._preferred_default(ticked)
            self._ds_user_override = target == ds
            self._set_default_session(ticked, target)
        else:
            self._ds_updating = True
            self.default_session.set_model(Gtk.StringList.new([]))
            self._ds_updating = False

        self.bump.set_active(conf.get("bump_version", "yes") == "yes")
        self.clean.set_active(conf.get("clean_pacman_cache", "no") == "yes")
        self.remove_build.set_active(conf.get("remove_build_folder", "no") == "yes")

    def _reset(self):
        self._apply(DEFAULTS)
        self.status.set_text(_("Reset to defaults; click Save & Continue to apply."))

    # ── kernel detection ────────────────────────────────────────────
    def _detect(self):
        self.detect_btn.set_sensitive(False)
        self.kernel_status.set_text(_("Detecting…"))
        cur1, cur2 = self._selected(self.kernel1), self._selected(self.kernel2)

        def worker():
            pairs = fn.list_kernels_with_repo()
            GLib.idle_add(self._apply_detected, pairs, cur1, cur2)

        threading.Thread(target=worker, daemon=True).start()

    def _apply_detected(self, pairs, cur1, cur2):
        self.detect_btn.set_sensitive(True)
        self._update_cachyos_row()
        if not pairs:
            self.kernel_status.set_text(_("None found; sync repos first. Keeping the built-in list."))
            return
        self._kernel_pairs = pairs
        self._populate_kernels(cur1, cur2)
        self.kernel_status.set_text(ngettext("Found {count} kernel.", "Found {count} kernels.", len(pairs)).format(
            count=len(pairs)))

    def _update_cachyos_row(self):
        """Show the opt-in 'Enable CachyOS repo' row only when the repo is off (and
        the build scripts are present, since the fix runs through them)."""
        off = fn.BUILD_SCRIPTS is not None and not fn.cmd_ok(["pacman", "-Sl", "cachyos"])
        self.cachyos_row.set_visible(off)
        if off:
            self.cachyos_note.set_text(
                _("CachyOS repo is disabled (Kiro's default); enable it to add the "
                  "CachyOS-only kernels (eevdf, hardened, server, …)."))

    def _enable_cachyos(self):
        self.cachyos_btn.set_sensitive(False)
        self.kernel_status.set_text(_("Enabling CachyOS repo…"))

        def on_line(line):
            text = line.strip()
            if text:
                self.kernel_status.set_text(text[:90])

        def on_done(code):
            self.cachyos_btn.set_sensitive(True)
            if code == 0:
                self.kernel_status.set_text(_("CachyOS repo enabled; refreshing kernels…"))
                self._detect()  # re-detects and hides the row (repo now active)
            else:
                self.kernel_status.set_text(_("Enabling CachyOS failed (exit {code}).").format(code=code))
                self._update_cachyos_row()

        fn.run_hostprep_fix(["enable_cachyos"], on_line, on_done)

    @staticmethod
    def _source_of(repo, name):
        """Bucket a kernel for the source filter — cachyos by name (it ships from
        both cachyos and chaotic-aur), the rest by serving repo."""
        if name.startswith("linux-cachyos"):
            return "CachyOS"
        if repo in OFFICIAL_REPOS:
            return "Official Arch"
        return "Chaotic"

    def _filtered_kernel_names(self):
        cat = KERNEL_SOURCES[self.kernel_source.get_selected()]
        return [n for r, n in self._kernel_pairs
                if cat == "All" or self._source_of(r, n) == cat]

    def _populate_kernels(self, first_sel, second_sel):
        """Fill both dropdowns from the master list narrowed by the source filter,
        keeping the given selections when they survive the filter."""
        names = self._filtered_kernel_names()
        self._kern_updating = True
        if names:
            self._set_options(self.kernel1, names, first_sel if first_sel in names else names[0])
        else:
            self.kernel1.set_model(Gtk.StringList.new([]))
        second_opts = [NONE] + names
        self._set_options(self.kernel2, second_opts, second_sel if second_sel in second_opts else NONE)
        self._kern_updating = False

    def _on_kernel_source_changed(self, _dropdown, _param):
        if self._kern_updating:
            return
        self._populate_kernels(self._selected(self.kernel1), self._selected(self.kernel2))

    # ── helpers ─────────────────────────────────────────────────────
    @staticmethod
    def _set_options(dropdown, items, current):
        dropdown.set_model(Gtk.StringList.new(items))
        dropdown.set_selected(items.index(current) if current in items else 0)

    @staticmethod
    def _selected(dropdown):
        item = dropdown.get_selected_item()
        return item.get_string() if item is not None else None

    @staticmethod
    def _select(dropdown, items, value):
        dropdown.set_selected(items.index(value) if value in items else 0)

    def _save(self):
        checked = [n for n, cb in self.edition_checks.items() if cb.get_active()]
        if not checked:
            self.status.set_text(_("Tick at least one desktop or window manager; an ISO needs a session."))
            return
        fn.set_conf("nvidia_driver", NVIDIA[self.nvidia.get_selected()])
        first = self._selected(self.kernel1)
        second = self._selected(self.kernel2)
        kernels = [first] + ([second] if second and second not in (NONE, first) else [])
        fn.set_conf("kernel", " ".join(k for k in kernels if k))
        fn.set_conf("editions", " ".join(checked))
        ds = self._selected(self.default_session)
        if ds:
            fn.set_conf("default_session", ds)
        fn.set_conf("bump_version", "yes" if self.bump.get_active() else "no")
        fn.set_conf("clean_pacman_cache", "yes" if self.clean.get_active() else "no")
        fn.set_conf("remove_build_folder", "yes" if self.remove_build.get_active() else "no")
        self._apply_package_choice(checked)
        self.window.navigate("packages")

    def _apply_package_choice(self, editions):
        choice = self.package_choice.get_selected()
        if choice:
            fn.write_excludes(fn.lean_excludes(editions) if choice == 2 else set())
        # Back to Keep, so saving this page again does not undo changes made on the Packages page.
        self.package_choice.set_selected(0)

    # ── import a shareable build profile (settings + package selection) ─
    def _import_profile(self):
        if not fn.build_conf_path():
            self.status.set_text(_("{repo} clone not found; fix it on the Pre-flight screen.").format(
                repo=fn.REPO_NAME))
            return
        dialog = Gtk.FileDialog()
        dialog.set_title(_("Import build profile"))
        dialog.set_initial_folder(Gio.File.new_for_path(str(fn.profiles_dir())))
        flt = Gtk.FileFilter()
        flt.set_name(_("Kiro build profiles"))
        flt.add_pattern(f"*{fn.PROFILE_EXT}")
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(flt)
        dialog.set_filters(filters)
        dialog.open(self.window, None, self._on_profile_open_ready)

    def _on_profile_open_ready(self, dialog, result):
        try:
            gfile = dialog.open_finish(result)
        except GLib.Error:
            return
        if not gfile:
            return
        settings, excludes = fn.read_build_profile(gfile.get_path())
        conf = fn.read_conf()
        conf.update(settings)
        self._apply(conf)
        fn.write_excludes(excludes)
        self.package_choice.set_selected(0)
        self.status.set_text(ngettext(
            "Imported profile; {count} package to remove. Review the settings, then click Save & Continue.",
            "Imported profile; {count} packages to remove. Review the settings, then click Save & Continue.",
            len(excludes)).format(count=len(excludes)))
