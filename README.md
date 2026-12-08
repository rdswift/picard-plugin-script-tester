# Script Tester

This plugin adds a **Script Tester** page to Picard's options dialog. It provides a convenient way to experiment with tagger scripts without having to load and process files.

The page contains three script editors:

- **Initialization script** - evaluated first. Use this to set up variables with `$set` or other functions.
- **Script to test** - evaluated after the initialization script and before the display script.
- **Display script** - evaluated last. Use this to format the result that is displayed.

The three scripts are combined in the order *initialization script* + *script to test* + *display script* and evaluated whenever any of the scripts changes. The result is shown in the **Result** output box.

Each script is parsed individually as it is edited. If a script contains an error, the Result box identifies the script containing the error and displays the parser's error message.

The initialization script can be saved to the plugin configuration using the **Save** button. The **Restore** button reloads the last saved value, which is also loaded automatically when the plugin starts.

## Contributing

Please see the [Contribution Guidelines for MusicBrainz Picard Plugins](https://github.com/metabrainz/picard-plugins-registry/blob/main/PLUGIN_CONTRIBUTING.md) on how to help with development of this plugin.
