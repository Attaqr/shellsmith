"""ShellSmith: a terminal UI for looking up ethical hacking commands.

Browse commands per tool or search across all tools. Select a command to
see its description, the populated command and its requirements in the
preview panel.

The window does not load any data itself. The caller passes in the
populated command templates. The stylesheet ``test_window.tcss`` must be
in the same folder.
"""

from typing import TYPE_CHECKING
from rich.markup import escape
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import DataTable, Footer, Header, Input, Static

if TYPE_CHECKING:
    from layout.model.commandTemplates import CommandTemplate

CommandRow = tuple[str, "CommandTemplate"]

HIGHLIGHT = "#E3B341" 
TEXT = "#E6EDF3"
MUTED = "#8B949E"
BLUE = "#79C0FF"

class CommandTable(DataTable):
    """DataTable where left/right arrows switch tools.

    A plain DataTable uses the left and right arrows to move between
    columns, which is useless in row mode. Here they are forwarded to the
    app's tool switching actions instead.
    """

    BINDINGS = [
        Binding("right", "app.next_tool", "Next tool"),
        Binding("left", "app.previous_tool", "Previous tool"),
    ]


class ShellSmithWindow(App):
    """Main application window.

    Shows a search bar, a table of commands for the current tool and a
    preview panel for the selected command. Typing in the search bar
    filters the commands of all tools at once.
    """

    TITLE = "SHELLSMITH"
    SUB_TITLE = "CRAFT YOUR COMMAND LINE"

    CSS_PATH = "test_window.tcss"

    BINDINGS = [
        Binding(
            "ctrl+right,ctrl+n", "next_tool", "Next tool", priority=True
        ),
        Binding(
            "ctrl+left,ctrl+p",
            "previous_tool",
            "Previous tool",
            priority=True,
        ),
        Binding("slash", "focus_search", "Search"),
        Binding("escape", "clear_selection", "Clear"),
        Binding("ctrl+q", "quit", "Quit"),
    ]

    def __init__(
        self,
        command_groups: dict[str, list["CommandTemplate"]],
    ) -> None:
        """Initialize the app state.

        Args:
            command_groups: Tool name to a list of populated command
                templates.
        """
        super().__init__()
        self.groups = command_groups
        self.tools = list(self.groups.keys())
        self.tool_index = 0
        self.search_results = False
        # Always a list of (tool, template), in both modes.
        self.visible_commands: list[CommandRow] = []

    @property
    def current_tool(self) -> str:
        """Return the key of the currently selected tool."""
        return self.tools[self.tool_index]

    def compose(self) -> ComposeResult:
        """Build the widget tree of the main screen."""
        yield Header()

        with Vertical(id="main-container"):

            with Horizontal(id="tool-header"):
                yield Static("TOOL", id="tool-label")
                yield Static("", id="current-tool")

            yield Input(
                placeholder="Search all commands...",
                id="search-input",
            )

            yield Static("AVAILABLE COMMANDS", id="section-title")

            yield CommandTable(
                id="command-table",
                cursor_type="row",
                zebra_stripes=True,
            )

            yield Static(
                "← → Switch tools (Ctrl+← → in search)    ↑ ↓ Select    "
                "ENTER Confirm    / Search    ESC Clear",
                id="help-text",
            )

            yield Static("No command selected", id="command-preview")

        yield Footer()

    def on_mount(self) -> None:
        """Set up the table columns, load the first tool, focus search."""
        table = self.query_one("#command-table", DataTable)
        table.add_columns("NAME", "COMMAND")
        self.update_tool()
        self.query_one("#search-input", Input).focus()

    def fill_table(self, items: list[CommandRow], show_tool: bool) -> None:
        """Replace the table contents with the given commands.

        Args:
            items: The (tool, template) rows to display.
            show_tool: Prefix the name with the tool name, which is useful
                when results from several tools are shown together.
        """
        table = self.query_one("#command-table", DataTable)
        table.clear()
        self.visible_commands = items

        for tool, template in items:
            if show_tool:
                label = f"{tool.upper()} - {template.name}"
            else:
                label = template.name
            table.add_row(label, template.command)

        if items:
            table.move_cursor(row=0)

    def set_preview(self, text: str) -> None:
        """Update the preview panel with the given markup text."""
        self.query_one("#command-preview", Static).update(text)

    def update_tool(self) -> None:
        """Show all commands of the current tool and reset the preview."""
        self.search_results = False
        self.query_one("#current-tool", Static).update(
            self.current_tool.upper()
        )

        items = [
            (self.current_tool, template)
            for template in self.groups[self.current_tool]
        ]
        self.fill_table(items, show_tool=False)
        self.set_preview("No command selected")

    def on_input_changed(self, event: Input.Changed) -> None:
        """Filter the commands of all tools while the user types.

        An empty search term returns to the normal tool view.
        """
        search_term = event.value.strip().lower()

        # Empty search bar: back to the normal tool view.
        if not search_term:
            self.update_tool()
            return

        self.search_results = True
        self.query_one("#current-tool", Static).update("ALL TOOLS")

        matches = [
            (tool, template)
            for tool, templates in self.groups.items()
            for template in templates
            if search_term in tool.lower()
            or search_term in template.name.lower()
            or search_term in template.description.lower()
            or search_term in template.command.lower()
        ]

        self.fill_table(matches, show_tool=True)
        self.set_preview(
            "No command selected" if matches else "No matching commands found"
        )

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Move focus to the results table when Enter is pressed."""
        if self.visible_commands:
            self.query_one("#command-table", DataTable).focus()

    def action_next_tool(self) -> None:
        """Switch to the next tool and clear the search bar."""
        self.tool_index = (self.tool_index + 1) % len(self.tools)
        self.query_one("#search-input", Input).value = ""
        self.update_tool()

    def action_previous_tool(self) -> None:
        """Switch to the previous tool and clear the search bar."""
        self.tool_index = (self.tool_index - 1) % len(self.tools)
        self.query_one("#search-input", Input).value = ""
        self.update_tool()

    def action_focus_search(self) -> None:
        """Move focus to the search bar."""
        self.query_one("#search-input", Input).focus()

    def action_clear_selection(self) -> None:
        """Clear the search, or reset the preview if nothing is searched."""
        search_input = self.query_one("#search-input", Input)

        if self.search_results or search_input.value:
            # Setting the value triggers on_input_changed -> update_tool.
            search_input.value = ""
            search_input.focus()
        else:
            self.set_preview("No command selected")

    def on_data_table_row_highlighted(
        self, event: DataTable.RowHighlighted
    ) -> None:
        """Show the highlighted command in the preview panel."""
        row = event.cursor_row

        if row < 0 or row >= len(self.visible_commands):
            return

        tool, template = self.visible_commands[row]
        requires = ", ".join(template.requires) or "-"

        self.set_preview(
            f"[bold {HIGHLIGHT}]{tool.upper()}[/] [{MUTED}]»[/] "
            f"[bold {TEXT}]{escape(template.name)}[/]\n"
            f"[{MUTED}]{escape(template.description)}[/]\n"
            f"[bold {BLUE}]{escape(template.command)}[/]\n"
            f"[{MUTED}]Requires:[/] [{TEXT}]{escape(requires)}[/]"
        )

    def on_data_table_row_selected(
        self, event: DataTable.RowSelected
    ) -> None:
        """Exit the app and return the selected command string."""
        row = event.cursor_row

        if row < 0 or row >= len(self.visible_commands):
            return

        _tool, template = self.visible_commands[row]
        self.exit(template.command)