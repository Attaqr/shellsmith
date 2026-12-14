from layout.controller import targetController
from layout.model import targetModel
from layout.services import filterHosts, readHosts
from layout.view.window import ShellSmithWindow
import sys
from pathlib import Path


def main() -> None:
    """Read the hosts file, populate the commands and start the GUI."""
    readHostsObject = readHosts.ReadHosts("/etc/hosts")
    latestEntry = readHostsObject.read_hosts()

    filterHostsObject = filterHosts.FilterHosts()
    ip_addresses, domains = filterHostsObject.filter_hosts(latestEntry)

    targetModelObject = targetModel.TargetModel(
        domain=domains[0] if domains else None,
        ip=ip_addresses[0] if ip_addresses else None,
    )

    targetControllerObject = targetController.TargetController(
        target=targetModelObject
    )

    selected = ShellSmithWindow(
        command_groups=targetControllerObject.get_populated_command_groups()
    ).run()

    if not selected:
        return

    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(selected)
    else:
        print(selected)


if __name__ == "__main__":
    main()