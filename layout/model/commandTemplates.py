from dataclasses import dataclass

commands = {}

@dataclass
class CommandTemplate:
    """A template for a command to be run against a target.
    Attributes:
        name: The name of the command.
        description: A description of what the command does.
        command: The command string with placeholders.
        requires: A list of dependencies required to run the command.
    """
    name: str
    description: str
    command: str
    requires: list[str]
 

ffuf_commands = [
    CommandTemplate(
        name="subdomain fuzzing",
        description="Fuzzing for subdomains using ffuf",
        command="ffuf -H 'Host: FUZZ.{domain}' -u http://{domain} -w /usr/share/seclists/Discovery/DNS/subdomains-top1million-110000.txt",
        requires=["ffuf", "seclists"]
    ),
    CommandTemplate(
        name="directory fuzzing",
        description="Fuzzing for directories using ffuf",
        command="ffuf -u http://{domain}/FUZZ -w /usr/share/seclists/Discovery/Web-Content/common.txt",
        requires=["ffuf", "seclists"]
    ),  
]

nmap_commands = [
    CommandTemplate(
        name="basic scan",
        description="Perform a basic nmap scan",
        command="nmap -sS -Pn {target}",
        requires=["nmap"]
    ),
    CommandTemplate(
        name="service version and script detection",
        description="Detect service versions and run scripts using nmap",
        command="nmap -sV -sC {target}",
        requires=["nmap"]
    ),
    CommandTemplate(
        name="simple all tcp port scan",
        description="Perform a simple scan of all TCP ports",
        command="nmap -p- {target}",
        requires=["nmap"]
    ),
    CommandTemplate(
        name="simple udp scan",
        description="Perform a UDP scan",
        command="nmap -sU {target}",
        requires=["nmap"]
    )
]

gobuster_commands = [
    CommandTemplate(
        name="directory fuzzing",
        description="Fuzzing for directories using gobuster",
        command="gobuster dir -u http://{domain} -w /usr/share/seclists/Discovery/Web-Content/common.txt",
        requires=["gobuster", "seclists"]
    ),
    CommandTemplate(
        name="subdomain fuzzing",
        description="Fuzzing for subdomains using gobuster",
        command="gobuster dns -d {domain} -w /usr/share/seclists/Discovery/DNS/subdomains-top1million-110000.txt",
        requires=["gobuster", "seclists"]
    )
]

nikto_commands = [
    CommandTemplate(
        name="basic nikto scan",
        description="Perform a basic nikto scan",
        command="nikto -h {target}",
        requires=["nikto"]
    ),
    CommandTemplate(
        name="scan with SSL support",
        description="Perform a nikto scan with SSL support",
        command="nikto -h {target} -ssl",
        requires=["nikto"]
    )
]

python_commands = [
    CommandTemplate(
        name="python web server",
        description="Sets up python3 http server on port 8000",
        command="python3 -m http.server 8000",
        requires=["python3"]
    )
]

nc_commands = [
    CommandTemplate(
        name="netcat listener",
        description="Sets up a netcat listener on port 4444",
        command="nc -lvnp 4444",
        requires=["nc"]
    )
]

webcrawler_commands = [
    CommandTemplate(
        name="webcrawler script",
        description="Crawl a website and list all the links",
        command="python ~/Desktop/ReconSpider.py http://{domain}",
        requires=["webcrawler"]
    )
]

def get_command_groups():
    """Return a dictionary of command groups for different tools.
    Returns:
        A dict of tool name to a list of CommandTemplate objects.
    """
    commands['ffuf'] = ffuf_commands
    commands['nmap'] = nmap_commands
    commands['gobuster'] = gobuster_commands
    commands['nikto'] = nikto_commands
    commands['python'] = python_commands
    commands['nc'] = nc_commands
    commands['webcrawler'] = webcrawler_commands
    return commands



