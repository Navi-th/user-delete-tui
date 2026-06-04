"""
app.py — main Textual TUI application.
"""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.reactive import reactive
from textual.widgets import (
    Button, DataTable, Footer, Header,
    Input, Label, ListView, ListItem, Log,
)
from textual.containers import Horizontal, Vertical

from src import db as database
from src import audit
from src.modals import ConfirmScreen, SelectModeScreen, ConnectionScreen


class DeleteTUI(App):

    TITLE = "⚡ DATASTREAM PURGE ⚡ Supabase Neural Interface"

    BINDINGS = [
        Binding("f",      "fetch",      "◈ Fetch",         show=True),
        Binding("m",      "mode",       "◈ Mode",          show=True),
        Binding("d",      "delete",     "◈ Purge",         show=True),
        Binding("a",      "select_all", "◈ Select All",    show=True),
        Binding("escape", "clear_sel",  "◈ Clear",         show=True),
        Binding("ctrl+c", "quit",       "◈ Exit",          show=True),
    ]

    CSS = """
    /* ── Matrix/Cyberpunk Theme ───────────────────── */
    Screen {
        background: #000a00;
    }
    
    Header {
        background: #001a00;
        color: #00ff41;
        text-style: bold;
        border-bottom: double #00ff41;
    }
    
    Footer {
        background: #001a00;
        color: #39ff14;
        border-top: solid #00ff41;
    }
    
    /* ── top bar ──────────────────────────────── */
    #top-bar {
        height: 3;
        background: #001a00;
        layout: horizontal;
        align: left middle;
        padding: 0 2;
        border-bottom: solid #00ff41;
    }
    
    #uid-input { 
        width: 28;
        margin-right: 2;
        background: #000a00;
        border: solid #00ff41;
        color: #39ff14;
    }
    #uid-input:focus { 
        border: double #00ff41;
        background: #002000;
    }
    
    #btn-fetch {
        min-width: 12;
        margin-right: 1;
        background: #001a00;
        color: #00ff41;
        border: solid #00ff41;
        text-style: bold;
    }
    
    #btn-mode {
        min-width: 12;
        margin-right: 1;
        background: #000a00;
        color: #39ff14;
        border: solid #00ff41;
    }
    
    #btn-delete {
        min-width: 12;
        margin-right: 2;
        background: #1a0000;
        color: #ff0000;
        border: solid #ff0000;
        text-style: bold;
    }
    
    #btn-delete:disabled {
        background: #0a0000;
        color: #440000;
        border: solid #440000;
    }
    
    Button:hover {
        background: #002000;
        text-style: bold;
    }
    
    #mode-badge {
        width: auto;
        color: #00ff41;
        content-align: center middle;
        padding: 0 2;
        text-style: bold;
        border-left: solid #00ff41;
    }

    /* ── body ──────────────────────────────────── */
    #body { 
        layout: horizontal; 
        height: 1fr; 
    }

    /* ── sidebar ───────────────────────────────── */
    #sidebar {
        width: 32;
        border-right: double #00ff41;
        background: #000a00;
        layout: vertical;
    }
    
    #sidebar-title {
        padding: 1 2;
        color: #00ff41;
        height: 3;
        content-align: center middle;
        background: #001a00;
        border-bottom: solid #00ff41;
        text-style: bold;
    }
    
    #table-list { 
        height: 1fr;
        background: #000a00;
        padding: 1 0;
    }
    
    ListItem { 
        padding: 0 2;
        color: #39ff14;
        height: 1;
        margin: 0;
    }
    
    ListItem.has-data {
        color: #00ff41;
        text-style: bold;
    }
    
    ListItem.active-table {
        background: #002000;
        color: #00ff41;
        text-style: bold reverse;
        border-left: solid #ff0000;
        padding-left: 1;
    }
    
    ListItem:hover {
        background: #001a00;
    }
    
    #sidebar-hint {
        padding: 1 2;
        color: #00ff41;
        height: 3;
        content-align: center middle;
        background: #001a00;
        border-top: solid #00ff41;
    }

    /* ── main panel ─────────────────────────────── */
    #main { 
        width: 1fr; 
        layout: vertical;
        background: #000a00;
    }

    /* ── selection info bar ──────────────────────── */
    #sel-bar {
        height: 3;
        background: #001a00;
        layout: horizontal;
        align: left middle;
        padding: 0 2;
        border-bottom: solid #00ff41;
    }
    
    #sel-info { 
        color: #00ff41;
        width: 1fr;
        text-style: bold;
        content-align: left middle;
    }
    
    #btn-all {
        min-width: 18;
        margin-left: 2;
        background: #000a00;
        color: #39ff14;
        border: solid #00ff41;
    }
    
    #btn-none {
        min-width: 18;
        margin-left: 1;
        background: #000a00;
        color: #39ff14;
        border: solid #00ff41;
    }
    
    #sel-bar Button:hover {
        background: #002000;
        color: #00ff41;
    }

    /* ── data table ──────────────────────────────── */
    #data-table { 
        height: 1fr;
        background: #000a00;
        color: #39ff14;
        padding: 0;
    }
    
    DataTable > .datatable--header {
        background: #001a00;
        color: #00ff41;
        text-style: bold;
    }
    
    DataTable > .datatable--cursor {
        background: #002000;
        color: #00ff41;
    }
    
    DataTable:focus > .datatable--cursor {
        background: #003000;
        color: #00ff41;
        text-style: bold;
    }
    
    DataTable > .datatable--odd-row {
        background: #000a00;
    }
    
    DataTable > .datatable--even-row {
        background: #001000;
    }

    /* ── log panel ───────────────────────────────── */
    #log-panel {
        height: 10;
        border-top: double #00ff41;
        background: #000a00;
        color: #39ff14;
        padding: 1 2;
    }
    
    /* ── Modal Styling ────────────────────────────── */
    .modal-screen {
        align: center middle;
    }
    
    #modal-dialog {
        width: 70;
        height: auto;
        background: #000a00;
        border: double #ff0000;
        padding: 2;
    }
    
    #modal-message {
        color: #00ff41;
        text-align: center;
        padding: 2;
    }
    
    #modal-buttons {
        layout: horizontal;
        height: auto;
        align: center middle;
        padding: 2;
    }
    
    #modal-buttons Button {
        margin: 0 2;
        min-width: 20;
    }
    
    Button.confirm-yes {
        background: #1a0000;
        color: #ff0000;
        border: double #ff0000;
        text-style: bold;
    }
    
    Button.confirm-no {
        background: #001a00;
        color: #00ff41;
        border: solid #00ff41;
    }
    """

    # ── reactive state ──────────────────────────────────────────
    current_user:  reactive[str] = reactive("")
    current_table: reactive[str] = reactive("")
    select_mode:   reactive[str] = reactive("multi")  # multi | single | whole

    table_meta:   dict = {}
    selected_ids: set  = set()
    _client = None

    # ── layout ──────────────────────────────────────────────────
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)

        with Horizontal(id="top-bar"):
            yield Input(placeholder="⚡ ENTER TARGET ID...", id="uid-input")
            yield Button("▶ SCAN",    variant="success", id="btn-fetch")
            yield Button("◈ MODE",    variant="default", id="btn-mode")
            yield Button("⚠ PURGE",   variant="error",   id="btn-delete", disabled=True)
            yield Label("⟨ MODE: [#00ff41]MULTI[/] ⟩", id="mode-badge")

        with Horizontal(id="body"):

            # sidebar
            with Vertical(id="sidebar"):
                yield Label("▼ DATASTREAMS ▼", id="sidebar-title")
                yield ListView(id="table-list")
                yield Label("↑↓ NAV | ⏎ SELECT", id="sidebar-hint")

            # main
            with Vertical(id="main"):
                with Horizontal(id="sel-bar"):
                    yield Label("⟨ NO TARGETS LOCKED ⟩", id="sel-info")
                    yield Button("◈ LOCK ALL", id="btn-all",  variant="default")
                    yield Button("◈ UNLOCK",   id="btn-none", variant="default")
                yield DataTable(id="data-table", cursor_type="row")
                yield Log(id="log-panel", highlight=True)

        yield Footer()

    # ── mount ────────────────────────────────────────────────────
    def on_mount(self) -> None:
        self._log("[dim]⟨ SYSTEM READY ⟩ Initialize connection and input target credentials...[/dim]")
        # Show connection screen first
        self.push_screen(ConnectionScreen(), self._on_credentials_provided)

    def _on_credentials_provided(self, credentials: dict | None) -> None:
        """Callback when user provides Supabase credentials."""
        if credentials is None:
            self._log("[#ff0000]✗ CONNECTION ABORTED ⟩ No credentials provided[/]")
            return
        
        try:
            self._client = database.get_client(
                url=credentials["url"],
                key=credentials["key"]
            )
            self._log("[#00ff41]✓ UPLINK ESTABLISHED ⟩ Neural bridge to Supabase active[/]")
            self._log(f"[dim]⟩ Connected to: {credentials['url']}[/dim]")
        except Exception as e:
            self._log(f"[#ff0000]✗ CONNECTION FAILED ⟩ {e}[/]")
            self._log("[dim]⟩ Press Ctrl+C to exit, then check credentials and try again[/dim]")

    # ── helpers ──────────────────────────────────────────────────
    def _log(self, msg: str) -> None:
        self.query_one("#log-panel", Log).write_line(msg)

    def _update_mode_badge(self) -> None:
        labels = {
            "multi":  "⟨ MODE: [#00ff41]MULTI[/] ⟩",
            "single": "⟨ MODE: [#ffff00]SINGLE[/] ⟩",
            "whole":  "⟨ MODE: [#ff0000]PURGE ALL[/] ⟩",
        }
        self.query_one("#mode-badge", Label).update(labels[self.select_mode])

    def _update_sel_bar(self) -> None:
        info = self.query_one("#sel-info",    Label)
        btn  = self.query_one("#btn-delete",  Button)

        if self.select_mode == "whole":
            n = len(self.table_meta.get(self.current_table, {}).get("rows", []))
            if self.current_table:
                info.update(f"[#ff0000]⚠ PURGE MODE ⟩ {self.current_table}  ({n} RECORDS)[/]")
                btn.disabled = False
            else:
                info.update("[dim]⟨ SELECT DATASTREAM ⟩[/dim]")
                btn.disabled = True
        else:
            n = len(self.selected_ids)
            info.update(
                f"[#00ff41]⟨ {n} TARGETS LOCKED ⟩[/]" if n else "[dim]⟨ NO TARGETS LOCKED ⟩[/dim]"
            )
            btn.disabled = n == 0

    def _render_table(self, table: str) -> None:
        meta = self.table_meta.get(table, {})
        dt   = self.query_one("#data-table", DataTable)
        dt.clear(columns=True)

        if not meta.get("rows"):
            dt.add_column("info")
            dt.add_row(meta.get("error", "no records for this user in this table"))
            self._update_sel_bar()
            return

        dt.add_column("✓", width=3)
        for col in meta["columns"]:
            dt.add_column(str(col), width=16)

        for row in meta["rows"]:
            pk    = str(row.get("id") or list(row.values())[0])
            check = "☑" if pk in self.selected_ids else "☐"
            dt.add_row(check, *[str(v) for v in row.values()], key=pk)

        self._update_sel_bar()

    # ── fetch ─────────────────────────────────────────────────────
    def action_fetch(self) -> None:
        uid = self.query_one("#uid-input", Input).value.strip()
        if uid:
            self._do_fetch(uid)

    def _do_fetch(self, uid: str) -> None:
        if not self._client:
            self._log("[#ff0000]✗ UPLINK OFFLINE ⟩ Check neural bridge configuration[/]")
            return

        self.current_user  = uid
        self.current_table = ""
        self.selected_ids.clear()
        self.table_meta = {}

        lv = self.query_one("#table-list", ListView)
        lv.clear()
        self.query_one("#data-table", DataTable).clear(columns=True)
        self._log(f"[#00ff41]⟩⟩⟩ SCANNING TARGET ⟩ ID: {uid}[/]")

        self.table_meta = database.lookup_user(self._client, uid)

        # Count tables with data
        tables_with_data = 0
        total_rows = 0
        
        for table, meta in self.table_meta.items():
            has   = len(meta["rows"]) > 0
            count = len(meta["rows"])
            
            # Only show tables that have data
            if has:
                text = f"◈ {table}  [{count}]"
                item = ListItem(Label(text), id=f"table-{table}")
                item.add_class("has-data")
                # Store table name as a custom attribute
                item.table_name = table
                lv.append(item)
                
                tables_with_data += 1
                total_rows += count
                self._log(f"[#00ff41]  ✓ STREAM ⟩ {table}: {count} records[/]")
            
            if "error" in meta:
                self._log(f"[#ff0000]  ✗ ERROR ⟩ {table}: {meta['error']}[/]")

        if tables_with_data == 0:
            self._log("[#ffff00]⟨ SCAN COMPLETE ⟩ No data fragments detected[/]")
        else:
            self._log(f"[#00ff41]⟨ SCAN COMPLETE ⟩ {total_rows} records across {tables_with_data} datastreams[/]")
            self._log("[dim]⟩ Select datastream from sidebar to examine contents...[/dim]")
        
        self._update_sel_bar()

    # ── table selection ───────────────────────────────────────────
    def on_list_view_selected(self, event: ListView.Selected) -> None:
        table = getattr(event.item, 'table_name', None)
        if not table or table not in self.table_meta:
            return

        # highlight selected item
        for item in self.query("#table-list ListItem"):
            item.remove_class("active-table")
        event.item.add_class("active-table")

        self.current_table = table
        self.selected_ids.clear()
        self._render_table(table)
        self._log(f"[#00ff41]⟩ ANALYZING ⟩ {table}[/]")

    # ── row toggle ────────────────────────────────────────────────
    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        if not self.current_table or self.select_mode == "whole":
            return

        pk = event.row_key.value

        if self.select_mode == "single":
            # only one row at a time
            self.selected_ids = {pk} if pk not in self.selected_ids else set()
        else:
            # multi: toggle
            if pk in self.selected_ids:
                self.selected_ids.discard(pk)
            else:
                self.selected_ids.add(pk)

        self._render_table(self.current_table)

    # ── select all / none / mode ──────────────────────────────────
    def action_select_all(self) -> None:
        if not self.current_table or self.select_mode == "whole":
            return
        rows = self.table_meta.get(self.current_table, {}).get("rows", [])
        self.selected_ids = {
            str(r.get("id") or list(r.values())[0]) for r in rows
        }
        self._render_table(self.current_table)

    def action_clear_sel(self) -> None:
        self.selected_ids.clear()
        if self.current_table:
            self._render_table(self.current_table)
        self._update_sel_bar()

    def action_mode(self) -> None:
        def apply(result) -> None:
            if result is None:
                return
            self.select_mode = result
            self.selected_ids.clear()
            self._update_mode_badge()
            if self.current_table:
                self._render_table(self.current_table)
            self._log(f"[#00ff41]⟩ MODE SWITCH ⟩ {result.upper()}[/]")

        self.push_screen(SelectModeScreen(), apply)

    # ── button press router ───────────────────────────────────────
    def on_button_pressed(self, e: Button.Pressed) -> None:
        handlers = {
            "btn-fetch":  self.action_fetch,
            "btn-mode":   self.action_mode,
            "btn-delete": self.action_delete,
            "btn-all":    self.action_select_all,
            "btn-none":   self.action_clear_sel,
        }
        handler = handlers.get(e.button.id)
        if handler:
            handler()

    # ── delete ────────────────────────────────────────────────────
    def action_delete(self) -> None:
        if self.select_mode == "whole":
            self._delete_whole_table()
        else:
            self._delete_selected_rows()

    def _delete_selected_rows(self) -> None:
        if not self.selected_ids or not self.current_table:
            return

        ids = list(self.selected_ids)
        msg = (
            f"⚠ PURGE AUTHORIZATION REQUIRED ⚠\n\n"
            f"Targets: {len(ids)} records\n"
            f"Stream: {self.current_table}\n"
            f"User ID: {self.current_user}\n\n"
            f"This operation cannot be reversed."
        )

        def on_confirm(ok: bool) -> None:
            if not ok:
                self._log("[dim]⟨ PURGE ABORTED ⟩[/dim]")
                return
            try:
                count = database.delete_rows_by_ids(
                    self._client, self.current_table, "id", ids
                )
                audit.write("rows", self.current_table, self.current_user, ids, count)
                self._log(
                    f"[#00ff41]✓ PURGE COMPLETE ⟩ {count} records erased from "
                    f"{self.current_table} | Audit logged[/]"
                )
                self.selected_ids.clear()
                self._do_fetch(self.current_user)
            except Exception as e:
                self._log(f"[#ff0000]✗ PURGE FAILED ⟩ {e}[/]")

        self.push_screen(ConfirmScreen(msg), on_confirm)

    def _delete_whole_table(self) -> None:
        if not self.current_table:
            return

        meta = self.table_meta.get(self.current_table, {})
        n    = len(meta.get("rows", []))
        msg  = (
            f"⚠ FULL DATASTREAM PURGE ⚠\n\n"
            f"Stream: {self.current_table}\n"
            f"Records: ALL {n} entries\n"
            f"User ID: {self.current_user}\n\n"
            f"This operation is IRREVERSIBLE."
        )

        def on_confirm(ok: bool) -> None:
            if not ok:
                self._log("[dim]⟨ PURGE ABORTED ⟩[/dim]")
                return
            try:
                count = database.delete_whole_table_for_user(
                    self._client,
                    self.current_table,
                    meta["col"],
                    self.current_user,
                )
                audit.write(
                    "whole_table", self.current_table,
                    self.current_user, [], count
                )
                self._log(
                    f"[#00ff41]✓ DATASTREAM PURGED ⟩ {count} records erased from "
                    f"{self.current_table} | Audit logged[/]"
                )
                self._do_fetch(self.current_user)
            except Exception as e:
                self._log(f"[#ff0000]✗ PURGE FAILED ⟩ {e}[/]")

        self.push_screen(ConfirmScreen(msg), on_confirm)


def main():
    """Entry point for the console script."""
    DeleteTUI().run()
