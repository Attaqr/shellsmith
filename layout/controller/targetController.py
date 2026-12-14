from dataclasses import replace

import layout.model.commandTemplates as commandTemplates
import layout.model.targetModel as targetModel


class TargetController:
    """Populates the command templates with the values of a target."""

    def __init__(self, target: targetModel.TargetModel):
        """Store the target used to fill in the placeholders."""
        self.target = target

    def get_populated_command_groups(self):
        """Return the command groups with placeholders filled in.

        Returns:
            A dict of tool name to a list of CommandTemplate objects whose
            command field is populated with the target's values.
        """
        command_groups = commandTemplates.get_command_groups()

        populated_groups = {}

        for tool, group in command_groups.items():
            populated_groups[tool] = [
                replace(
                    template,
                    command=template.command.format(
                        domain=self.target.domain or "{domain}",
                        target=self.target.ip or "{target}",
                    ),
                )
                for template in group
            ]

        return populated_groups