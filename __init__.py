#
# Copyright (C) 2026 Bob Swift (rdswift)
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program; if not, see <https://www.gnu.org/licenses/>.

"""Script Tester plugin.

Adds a page to Picard's options dialog that can be used to interactively test
tagger scripts.  The initialization, display and test scripts are parsed
individually as they are edited, then combined and evaluated to produce the
result shown in the output box.
"""

from PyQt6 import (
    QtCore,
    QtGui,
)

from picard.plugin3.api import (
    OptionsPage,
    PluginApi,
    t_,
)
from picard.script.parser import ScriptParser

from .ui_options_script_tester import Ui_ScriptTesterOptionsPage

# Names used to identify the individual script parts in error messages.
PART_INITIALIZATION = "initialization"
PART_TEST = "test"
PART_DISPLAY = "display"
PART_COMBINED = "combined"

# The last saved initialization script.  This is loaded from the plugin
# configuration when the plugin is enabled, and updated by the save button.
initialization_script = ""


# def combine_scripts(initialization_script, test_script, display_script):
#     """Combine the scripts in the order used for evaluation.

#     Args:
#         initialization_script: Script evaluated first.
#         test_script: Script evaluated after the initialization script.
#         display_script: Script evaluated last.

#     Returns:
#         str: The three scripts concatenated in evaluation order.
#     """
#     return initialization_script + test_script + display_script


def parse_script(script):
    """Check that a script can be parsed by Picard's script parser.

    Args:
        script: The script text to check.

    Returns:
        str | None: The error message if the script is invalid, otherwise
        ``None``.
    """
    try:
        ScriptParser().parse(script)
    except Exception as exc:  # noqa: BLE001 - report any parser failure
        return str(exc)
    return None


def evaluate_scripts(initialization_script, test_script, display_script):
    """Validate and evaluate the scripts.

    Each script is parsed individually so that any error can be attributed to
    the script that caused it.  If all scripts are valid, they are combined in
    the order initialization, test, display and evaluated.

    Args:
        initialization_script: Script evaluated first.
        test_script: Script evaluated after the initialization script.
        display_script: Script evaluated last.

    Returns:
        tuple: ``(result, error_part, error_message)``.  On success,
        ``error_part`` and ``error_message`` are both ``None``.
    """
    scripts = (
        (PART_INITIALIZATION, initialization_script),
        (PART_TEST, test_script),
        (PART_DISPLAY, display_script),
    )
    for part, script in scripts:
        error = parse_script(script)
        if error is not None:
            return None, part, error

    parser = ScriptParser()

    # combined = combine_scripts(initialization_script, test_script, display_script)
    combined = initialization_script + test_script
    try:
        result = parser.eval(combined)
        old_length = len(str(result))
    except Exception as exc:  # noqa: BLE001 - report any evaluation failure
        return None, PART_COMBINED, str(exc)
    try:
        combined = initialization_script + test_script + display_script
        result = parser.eval(combined)
    except Exception as exc:  # noqa: BLE001 - report any evaluation failure
        return None, PART_COMBINED, str(exc)
    return str(result)[old_length:], None, None


class ScriptTesterOptionsPage(OptionsPage):
    TITLE = t_("ui.title", "Script Tester")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.ui = Ui_ScriptTesterOptionsPage()
        self.ui.setupUi(self)

        font = QtGui.QFontDatabase.systemFont(QtGui.QFontDatabase.SystemFont.FixedFont)
        self.ui.result_output.setFont(font)

        self._update_timer = QtCore.QTimer(self)
        self._update_timer.setSingleShot(True)
        self._update_timer.setInterval(150)
        self._update_timer.timeout.connect(self.update_result)

        for edit in (
            self.ui.initialization_script,
            self.ui.display_script,
            self.ui.test_script,
        ):
            edit.textChanged.connect(self._schedule_update)

        self.ui.save_initialization_script.clicked.connect(self.save_initialization_script)
        self.ui.restore_initialization_script.clicked.connect(self.restore_initialization_script)

        self.update_result()

    def load(self):
        """Load the saved scripts into the options page."""
        self.ui.initialization_script.setPlainText(initialization_script)
        self.ui.display_script.setPlainText("")
        self.ui.test_script.setPlainText("")
        self.update_result()

    def save(self):
        pass

    def _schedule_update(self):
        self._update_timer.start()

    def update_result(self):
        """Validate and evaluate the scripts, then display the outcome."""
        self._update_timer.stop()
        result, error_part, error_message = evaluate_scripts(
            self.ui.initialization_script.toPlainText(),
            self.ui.test_script.toPlainText(),
            self.ui.display_script.toPlainText(),
        )
        if error_part is None:
            self.ui.result_output.setPlainText(result)
        else:
            self.ui.result_output.setPlainText(self._format_error(error_part, error_message))

    def _format_error(self, part, message):
        if part == PART_COMBINED:
            header = self.api.tr("ui.error.combined", "Error evaluating the combined script:")
        else:
            names = {
                PART_INITIALIZATION: self.api.tr("ui.script.initialization", "initialization script"),
                PART_TEST: self.api.tr("ui.script.test", "script to test"),
                PART_DISPLAY: self.api.tr("ui.script.display", "display script"),
            }
            header = self.api.tr("ui.error.script", "Error in {script_name}:", script_name=names[part])
        return f"{header}\n{message}"

    def save_initialization_script(self):
        """Save the initialization script to the plugin configuration."""
        global initialization_script
        initialization_script = self.ui.initialization_script.toPlainText()
        self.api.plugin_config["initialization_script"] = initialization_script

    def restore_initialization_script(self):
        """Restore the last saved initialization script."""
        self.ui.initialization_script.setPlainText(initialization_script)


def enable(api: PluginApi):
    """Called when plugin is enabled."""
    global initialization_script

    api.plugin_config.register_option("initialization_script", "")

    initialization_script = api.plugin_config["initialization_script"]

    api.register_options_page(ScriptTesterOptionsPage)
