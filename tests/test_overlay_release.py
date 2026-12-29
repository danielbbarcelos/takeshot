"""Fechar o overlay tem de soltar a imagem da tela: o daemon vive por dias e cada
captura presa custa a tela inteira em memória."""

import weakref

import cairo
import gi
import pytest

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, Gtk  # noqa: E402

from takeshot.capture.model import Capture  # noqa: E402
from takeshot.config import Config  # noqa: E402
from takeshot.editor.overlay import OverlaySession  # noqa: E402
from takeshot.geom import Rect  # noqa: E402


@pytest.fixture(scope="module")
def app():
    if not Gtk.init_check():
        pytest.skip("precisa de display")
    app = Adw.Application(application_id="com.danielbarcelos.TakeshotTest", flags=Gio.ApplicationFlags.NON_UNIQUE)
    app.register(None)
    app.config = Config()
    app.overlay_session = None
    return app


def open_session(app) -> OverlaySession:
    """Monta as janelas sem apresentar: nada aparece na tela de quem roda os testes."""
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 640, 480)
    session = OverlaySession(
        app, Capture(surface, Rect(0, 0, 640, 480), 1.0),
        initial_selection="full", copy=False, save_path=None, on_finished=lambda: None,
    )
    session._ensure_toolbar()
    app.overlay_session = session
    return session


def test_closing_frees_the_captured_screen(app):
    session = open_session(app)
    capture = weakref.ref(session.capture)
    session._cancel()
    del session
    assert capture() is None


def test_events_after_closing_are_ignored(app):
    session = open_session(app)
    window = session.windows[0]
    session._cancel()
    window._on_drag_begin(None, 1, 1)
    window._on_drag_update(None, 2, 2)
    window._on_drag_end(None, 2, 2)
    window._on_click_pressed(None, 2, 1, 1)
    assert window._on_key_pressed(None, 0, 0, 0) is False
