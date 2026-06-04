"""
modals.py — reusable modal screens for the TUI.
"""

from textual.app import ComposeResult
from textual.widgets import Button, Label, Input
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen


class ConnectionScreen(ModalScreen):
    """
    Initial connection screen to input Supabase credentials.
    Dismisses with {"url": str, "key": str} or None (cancelled).
    """

    DEFAULT_CSS = """
    ConnectionScreen {
        align: center middle;
    }
    #connection-dialog {
        background: #000a00;
        border: double #00ff41;
        padding: 3;
        width: 90;
        height: auto;
    }
    #connection-title {
        color: #00ff41;
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }
    #connection-subtitle {
        color: #39ff14;
        text-align: center;
        margin-bottom: 2;
    }
    .cred-label {
        color: #00ff41;
        text-style: bold;
        margin-top: 1;
    }
    .cred-input {
        width: 100%;
        margin-bottom: 1;
        background: #001000;
        border: solid #00ff41;
        color: #39ff14;
    }
    .cred-input:focus {
        border: double #00ff41;
        background: #002000;
    }
    #connection-buttons {
        layout: horizontal;
        height: auto;
        align: center middle;
        margin-top: 2;
    }
    #connection-buttons Button {
        margin: 0 2;
        min-width: 20;
    }
    Button#btn-connect {
        background: #001a00;
        color: #00ff41;
        border: double #00ff41;
        text-style: bold;
    }
    Button#btn-connect:hover {
        background: #002000;
    }
    #connection-hint {
        color: #39ff14;
        text-align: center;
        margin-top: 2;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="connection-dialog"):
            yield Label("⚡ SUPABASE NEURAL LINK ⚡", id="connection-title")
            yield Label("Initialize connection to proceed", id="connection-subtitle")
            
            yield Label("▼ SUPABASE URL", classes="cred-label")
            yield Input(
                placeholder="https://your-project.supabase.co or http://127.0.0.1:54321",
                id="input-url",
                classes="cred-input"
            )
            
            yield Label("▼ SERVICE ROLE KEY", classes="cred-label")
            yield Input(
                placeholder="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                password=True,
                id="input-key",
                classes="cred-input"
            )
            
            with Horizontal(id="connection-buttons"):
                yield Button("⚡ CONNECT", id="btn-connect", variant="success")
            
            yield Label(
                "💡 Get credentials from: Supabase Dashboard → Settings → API",
                id="connection-hint"
            )

    def on_button_pressed(self, e: Button.Pressed) -> None:
        if e.button.id == "btn-connect":
            url = self.query_one("#input-url", Input).value.strip()
            key = self.query_one("#input-key", Input).value.strip()
            
            if url and key:
                self.dismiss({"url": url, "key": key})


class ConfirmScreen(ModalScreen):
    """
    Shows a yes/no confirmation dialog.
    Dismisses with True (confirmed) or False (cancelled).
    """

    DEFAULT_CSS = """
    ConfirmScreen {
        align: center middle;
    }
    #confirm-dialog {
        background: #000a00;
        border: double #ff0000;
        padding: 2 3;
        width: 80;
        height: auto;
    }
    #confirm-msg {
        margin-bottom: 2;
        color: #ffaa00;
        text-style: bold;
        text-align: center;
    }
    #confirm-btns {
        layout: horizontal;
        height: auto;
        align: center middle;
    }
    #confirm-btns Button {
        margin: 0 1;
        min-width: 18;
    }
    Button#yes {
        background: #1a0000;
        color: #ff0000;
        border: double #ff0000;
        text-style: bold;
    }
    Button#no {
        background: #001a00;
        color: #00ff41;
        border: solid #00ff41;
    }
    Button:hover {
        text-style: bold reverse;
    }
    """

    def __init__(self, msg: str) -> None:
        super().__init__()
        self.msg = msg

    def compose(self) -> ComposeResult:
        with Vertical(id="confirm-dialog"):
            yield Label(self.msg, id="confirm-msg")
            with Horizontal(id="confirm-btns"):
                yield Button("⚠ YES, PURGE", variant="error",   id="yes")
                yield Button("← GO BACK",    variant="default", id="no")

    def on_button_pressed(self, e: Button.Pressed) -> None:
        self.dismiss(e.button.id == "yes")


class SelectModeScreen(ModalScreen):
    """
    Lets the user pick a row-selection mode.
    Dismisses with: "multi" | "single" | "whole" | None (cancelled)
    """

    DEFAULT_CSS = """
    SelectModeScreen {
        align: center middle;
    }
    #mode-dialog {
        background: #000a00;
        border: double #00ff41;
        padding: 2 3;
        width: 50;
        height: auto;
        layout: vertical;
    }
    #mode-title {
        margin-bottom: 2;
        color: #00ff41;
        text-style: bold;
        text-align: center;
    }
    #mode-dialog Button {
        margin-bottom: 1;
        width: 100%;
        min-width: 40;
    }
    Button#multi {
        background: #001a00;
        color: #00ff41;
        border: solid #00ff41;
    }
    Button#single {
        background: #001000;
        color: #ffff00;
        border: solid #ffff00;
    }
    Button#whole {
        background: #1a0000;
        color: #ff0000;
        border: solid #ff0000;
    }
    Button#cancel {
        background: #000a00;
        color: #39ff14;
        border: solid #00ff41;
    }
    Button:hover {
        text-style: bold reverse;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="mode-dialog"):
            yield Label("◈ SELECT OPERATION MODE ◈", id="mode-title")
            yield Button("☑  MULTI-SELECT TARGETS",    id="multi",  variant="primary")
            yield Button("○  SINGLE-SELECT MODE",      id="single", variant="default")
            yield Button("⚠  PURGE ENTIRE STREAM",     id="whole",  variant="error")
            yield Button("←  GO BACK",                 id="cancel", variant="default")

    def on_button_pressed(self, e: Button.Pressed) -> None:
        self.dismiss(None if e.button.id == "cancel" else e.button.id)
