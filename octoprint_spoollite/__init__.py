from .database import SpoolLiteDatabase
import octoprint.plugin
from flask import jsonify


class SpoolLitePlugin(
    octoprint.plugin.StartupPlugin,
    octoprint.plugin.SimpleApiPlugin,
    octoprint.plugin.TemplatePlugin,
    octoprint.plugin.AssetPlugin,
):

    def on_after_startup(self):
        self.db = SpoolLiteDatabase()
        self._logger.info("SpoolLite started")

    ## ---------- API ----------

    def get_api_commands(self):
        return {
            "list_spools": [],
            "get_selected_spool": [],
            "select_spool": ["spool_id"]
        }

    def on_api_command(self, command, data):

        if command == "list_spools":
            return jsonify({
                "spools": self.db.list_spools(),
                "selected": self.db.get_selected_spool()
            })

        elif command == "get_selected_spool":
            return jsonify({
                "selected": self.db.get_selected_spool()
            })

        elif command == "select_spool":
            self.db.select_spool(int(data["spool_id"]))
            return jsonify({
                "ok": True,
                "selected": self.db.get_selected_spool()
            })

    ## ---------- UI ----------

    def get_template_configs(self):
        return [
            dict(
                type="settings",
                name="SpoolLite",
                custom_bindings=True
            )
        ]

    def get_assets(self):
        return dict(
            js=["js/spoollite.js"],
            css=["css/spoollite.css"]
        )


__plugin_name__ = "SpoolLite"
__plugin_pythoncompat__ = ">=3.8,<4"


def __plugin_load__():
    global __plugin_implementation__
    __plugin_implementation__ = SpoolLitePlugin()
