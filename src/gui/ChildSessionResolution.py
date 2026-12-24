"""Project-local dynamic desktop resolution for the ok-script Child Session page."""

from PySide6.QtCore import QSignalBlocker, QTimer, Qt, Signal
from PySide6.QtGui import QResizeEvent

from ok import Config, og
from ok.child_session import host
from ok.ui.qt.child_session import child_session_tab as tab_module, rdp_view as rdp_module
from ok.ui.qt.kit.cards import SettingRow
from ok.ui.qt.kit.inputs import ComboBox
from ok.ui.qt.kit.feedback import show_toast
from ok.util.logger import Logger

PRESETS = ((1280, 720), (1600, 900), (1920, 1080), (2560, 1440))
RESIZE_TIMEOUT_MS = 10000
logger = Logger.get_logger(__name__)


def _tr(text):
    app = getattr(og, 'app', None)
    return app.tr(text) if app is not None else text


def _size(value):
    if (isinstance(value, (tuple, list)) and len(value) == 2
            and all(type(v) is int and 200 <= v <= 8192 for v in value)):
        return tuple(value)
    return None


def _size_text(size):
    return f'{size[0]} x {size[1]}'


class ResolutionRdpView(rdp_module.RdpView):
    desktop_size_changed = Signal(int, int)

    def update_session_display_settings(self, width, height):
        """Request a display update on the existing IMsRdpClient9 connection."""
        if not self.is_connected or self._rdp is None:
            raise RuntimeError(_tr('Child session is not connected'))
        if _size((width, height)) is None:
            raise ValueError(_tr('Invalid desktop resolution'))
        # RDPEDISP expects physical width/height in mm. Use 96 DPI at 100% scale
        # and landscape orientation; the game client size is independent of this.
        physical_width = round(width * 25.4 / 96)
        physical_height = round(height * 25.4 / 96)
        result = self._rdp.UpdateSessionDisplaySettings(
            width, height, physical_width, physical_height, 0, 100, 100,
        )
        # comtypes raises on failed HRESULT; an explicit non-success result is
        # also treated as failure. S_OK alone does not confirm the new desktop.
        if result not in (None, 0):
            raise OSError(_tr('UpdateSessionDisplaySettings failed: {result}').format(result=result))

    def _notify_native_viewport(self):
        # AtlAxWin is the ActiveX container. Its client size is in native pixels,
        # not the Qt widget's logical coordinates or the remote desktop size.
        import win32con
        import win32gui

        left, top, right, bottom = win32gui.GetClientRect(self._hwnd)
        width, height = right - left, bottom - top
        if width > 0 and height > 0:
            # Force the container to lay out the in-place control even if the
            # Qt aspect ratio and native rectangle are unchanged.
            win32gui.SendMessage(
                self._hwnd, win32con.WM_SIZE, win32con.SIZE_RESTORED,
                width | (height << 16),
            )

    def refresh_preview(self):
        if not self.is_connected or self._rdp is None or not self._hwnd:
            return
        advanced = self._rdp.AdvancedSettings9
        try:
            # SmartSizing is explicitly settable on an active RDP connection.
            # Re-enable it after forcing ATL to re-evaluate its viewport.
            advanced.SmartSizing = False
            self._last_native_rect = None
            self._sync_native_window()
            self._notify_native_viewport()
        finally:
            advanced.SmartSizing = True

        import win32con
        import win32gui
        win32gui.RedrawWindow(
            self._hwnd, None, None,
            win32con.RDW_INVALIDATE | win32con.RDW_ALLCHILDREN,
        )


class ResolutionEvents(rdp_module._Events):
    def OnRemoteDesktopSizeChange(self, this, width, height):
        view = self.view
        if isinstance(view, ResolutionRdpView):
            view.desktop_size_changed.emit(int(width), int(height))


class ResolutionAspectView(tab_module.AspectView):
    def set_resolution(self, width, height):
        self.ratio = width / height
        self.resizeEvent(QResizeEvent(self.size(), self.size()))


class ResolutionChildSessionTab(tab_module.ChildSessionTab):
    """Keep the framework sign-in, agent, capture and session lifetime unchanged."""

    def __init__(self, config, device_manager, parent=None):
        preferences = Config('child_session_resolution', {'resolution': []})
        project_resolution = _size((config.get('child_session') or {}).get('resolution'))
        resolution = _size(preferences.get('resolution')) or project_resolution or host.DEFAULT_RESOLUTION
        effective_config = dict(config)
        effective_config['child_session'] = dict(config.get('child_session') or {}, resolution=resolution)
        super().__init__(effective_config, device_manager, parent)
        self.resolution_preferences = preferences
        self._pending_resolution = None
        self._observed_resolution = None

        self.resolution_combo = ComboBox(parent=self)
        choices = list(PRESETS)
        for size in (project_resolution, resolution):
            if size and size not in choices:
                choices.append(size)
        for size in choices:
            self.resolution_combo.addItem(_size_text(size), size)
        self._select_saved_resolution()
        self.resolution_combo.currentIndexChanged.connect(self._on_resolution_selected)
        self.resolution_row = self.settings_group.add_row(SettingRow(
            _tr('Desktop resolution'), '', self.resolution_combo,
        ))
        self.resolution_timer = QTimer(self)
        self.resolution_timer.setSingleShot(True)
        self.resolution_timer.timeout.connect(self._on_resolution_timeout)
        self.view.desktop_size_changed.connect(
            self._on_rdp_desktop_size, Qt.ConnectionType.QueuedConnection,
        )
        self._refresh_resolution_row()

    def _select_saved_resolution(self):
        with QSignalBlocker(self.resolution_combo):
            for index in range(self.resolution_combo.count()):
                if _size(self.resolution_combo.itemData(index)) == tuple(self.resolution):
                    self.resolution_combo.setCurrentIndex(index)
                    break

    def _refresh_resolution_row(self):
        self.resolution_combo.setEnabled(not self._starting and not self._pending_resolution)
        if self._pending_resolution:
            text = _tr('Waiting for desktop resolution confirmation: {size}').format(
                size=_size_text(self._pending_resolution))
        elif self.view.is_connected and self._observed_resolution:
            text = _tr('Desktop: {size}').format(
                size=_size_text(self._observed_resolution))
        else:
            text = _tr('Used on the next connection.')
        self.resolution_row.description_label.setText(text)
        self.resolution_row.description_label.setVisible(True)

    def _save_resolution(self, size):
        self.resolution = size
        self.resolution_preferences['resolution'] = list(size)
        self.aspect_view.set_resolution(*size)
        self._select_saved_resolution()

    def _on_resolution_selected(self, index):
        size = _size(self.resolution_combo.itemData(index))
        if size is None or size == tuple(self.resolution):
            return
        if self._starting or self._pending_resolution or self._disposed:
            self._select_saved_resolution()
            return
        if not self.view.is_connected:
            self._save_resolution(size)
            self._refresh_resolution_row()
            return

        self._pending_resolution = size
        self._refresh_resolution_row()
        self.resolution_timer.start(RESIZE_TIMEOUT_MS)
        try:
            self.view.update_session_display_settings(*size)
        except Exception as error:
            self._fail_resolution(_tr('Could not change desktop resolution: {error}').format(error=error))
            return
        self.refresh()

    def _confirm_resolution(self, size):
        if size != self._pending_resolution:
            return
        self.resolution_timer.stop()
        self._pending_resolution = None
        self._save_resolution(size)
        self._refresh_resolution_row()

    def _observe_desktop_size(self, size):
        if size is None or not self.view.is_connected:
            return
        if size == self._observed_resolution:
            return
        previous = self._observed_resolution or tuple(self.resolution)
        self._observed_resolution = size
        self.aspect_view.set_resolution(*size)
        if previous != size:
            try:
                self.view.refresh_preview()
            except Exception as error:
                logger.warning(f'child session preview refresh failed: {error}')
                show_toast(self, _tr('Could not refresh the desktop preview: {error}').format(error=error),
                           tone='warning')

    def _on_rdp_desktop_size(self, width, height):
        size = _size((width, height))
        # If there is an agent, let its actual screen size drive the preview
        # and confirmation; a stale status sample must not undo an event's size.
        agent_screen = _size((self._status.get('agent') or {}).get('screen'))
        if self.view.is_connected and size is not None:
            if agent_screen is None:
                self._observe_desktop_size(size)
                self._confirm_resolution(size)
            else:
                self.refresh()
        self._refresh_resolution_row()

    def _apply_status(self, status):
        super()._apply_status(status)
        if (not hasattr(self, 'resolution_combo')
                or not self._agent_launch_is_current(status.get('generation', self._launch_generation))):
            return
        size = _size((status.get('agent') or {}).get('screen'))
        if size is not None and self.view.is_connected:
            self._observe_desktop_size(size)
            self._confirm_resolution(size)
        self._refresh_resolution_row()

    def _fail_resolution(self, message):
        self.resolution_timer.stop()
        self._pending_resolution = None
        self._select_saved_resolution()
        self._refresh_resolution_row()
        show_toast(self, message, tone='warning')

    def _on_resolution_timeout(self):
        if self._pending_resolution:
            self._fail_resolution(_tr(
                'Desktop resolution was not confirmed; the previous setting was kept.'
            ))

    def _on_disconnected(self, reason):
        self._observed_resolution = None
        if self._pending_resolution:
            self._fail_resolution(_tr(
                'The session disconnected before the desktop resolution was confirmed.'
            ))
        super()._on_disconnected(reason)
        self._refresh_resolution_row()

    def dispose(self):
        self.resolution_timer.stop()
        self._pending_resolution = None
        super().dispose()


def install_child_session_resolution():
    """Install the project subclass before the framework constructs its main window."""
    rdp_module._Events = ResolutionEvents
    tab_module.RdpView = ResolutionRdpView
    tab_module.AspectView = ResolutionAspectView
    tab_module.ChildSessionTab = ResolutionChildSessionTab
