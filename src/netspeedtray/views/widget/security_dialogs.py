"""Theme-safe dialogs used by the optional local application password lock."""
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QDialogButtonBox
from netspeedtray.utils import styles as style_utils


def _dialog_style() -> str:
    colors = style_utils.semantic_colors()
    dark = style_utils.is_dark_mode()
    input_bg = "#383838" if dark else "#FFFFFF"
    border = "#606060" if dark else "#ADADAD"
    button_bg = "#4D4D4D" if dark else "#E1E1E1"
    hover_bg = "#5A5A5A" if dark else "#D0D0D0"
    return f"""
        QDialog {{ background-color: {colors['card_bg']}; color: {colors['text_primary']}; }}
        QLabel {{ color: {colors['text_primary']}; background: transparent; }}
        QLineEdit {{
            background-color: {input_bg}; color: {colors['text_primary']};
            border: 1px solid {border}; border-radius: 4px; padding: 7px;
            selection-background-color: {colors['accent']};
        }}
        QPushButton {{
            background-color: {button_bg}; color: {colors['text_primary']};
            border: 1px solid {border}; border-radius: 4px;
            padding: 6px 16px; min-width: 76px; min-height: 24px;
        }}
        QPushButton:hover {{ background-color: {hover_bg}; }}
        QPushButton:default {{ border: 1px solid {colors['accent']}; }}
    """


def password_prompt(parent, title: str, message: str):
    """Return (password, accepted) from a readable, theme-aware password dialog."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setModal(True)
    dialog.setMinimumWidth(360)
    dialog.setStyleSheet(_dialog_style())
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(22, 18, 22, 18)
    layout.setSpacing(14)
    label = QLabel(message, dialog)
    label.setWordWrap(True)
    layout.addWidget(label)
    field = QLineEdit(dialog)
    field.setEchoMode(QLineEdit.EchoMode.Password)
    field.setPlaceholderText("Passwort")
    layout.addWidget(field)
    buttons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
        parent=dialog,
    )
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    field.returnPressed.connect(dialog.accept)
    field.setFocus()
    accepted = dialog.exec() == QDialog.DialogCode.Accepted
    return field.text(), accepted


def confirm_dialog(parent, title: str, message: str) -> bool:
    """Return True only when the user explicitly confirms with Ja."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setModal(True)
    dialog.setMinimumWidth(360)
    dialog.setStyleSheet(_dialog_style())
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(22, 18, 22, 18)
    layout.setSpacing(16)
    label = QLabel(message, dialog)
    label.setWordWrap(True)
    layout.addWidget(label)
    buttons = QDialogButtonBox(parent=dialog)
    yes = buttons.addButton("Ja", QDialogButtonBox.ButtonRole.AcceptRole)
    no = buttons.addButton("Nein", QDialogButtonBox.ButtonRole.RejectRole)
    yes.clicked.connect(dialog.accept)
    no.clicked.connect(dialog.reject)
    layout.addWidget(buttons)
    return dialog.exec() == QDialog.DialogCode.Accepted
