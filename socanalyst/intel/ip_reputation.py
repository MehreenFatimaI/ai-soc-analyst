import ipaddress
import os
from dataclasses import dataclass

IpNetwork = ipaddress.IPv4Network | ipaddress.IPv6Network


@dataclass(frozen=True)
class IpReputation:
    ip: str
    category: str
    lists: tuple[str, ...] = ()

    @property
    def listed(self) -> bool:
        return bool(self.lists)

    @property
    def is_internal(self) -> bool:
        return self.category in ("private", "loopback", "link-local")

    def describe(self) -> str:
        text = f"{self.ip} is a {self.category} address"
        if self.lists:
            text += f" listed in: {', '.join(self.lists)}"
        return text


class ThreatIntel:
    """Blocklists kept on disk: one .txt file per list, one IP or CIDR range per line, '#' starts a comment."""

    def __init__(self, lists: dict[str, list[IpNetwork]]) -> None:
        self._lists = lists

    @classmethod
    def load(cls, folder: str) -> "ThreatIntel":
        lists: dict[str, list[IpNetwork]] = {}
        if not os.path.isdir(folder):
            return cls(lists)
        for name in sorted(os.listdir(folder)):
            if name.endswith(".txt"):
                with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as file:
                    lists[name.removesuffix(".txt")] = cls._parse(file.read().splitlines())
        return cls(lists)

    @staticmethod
    def _parse(lines: list[str]) -> list[IpNetwork]:
        networks = []
        for line in lines:
            entry = line.split("#", 1)[0].strip()
            try:
                networks.append(ipaddress.ip_network(entry, strict=False))
            except ValueError:
                continue
        return networks

    @property
    def list_names(self) -> list[str]:
        return list(self._lists)

    def lists_containing(self, address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> tuple[str, ...]:
        return tuple(name for name, networks in self._lists.items()
                     if any(address.version == n.version and address in n for n in networks))


class IpReputationChecker:
    """Checks an IP offline: what kind of address it is and which local blocklists name it. Nothing is sent out."""

    _DOCUMENTATION = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24",
                                                         "2001:db8::/32")]

    def __init__(self, intel: ThreatIntel) -> None:
        self._intel = intel

    def check(self, ip: str) -> IpReputation:
        try:
            address = ipaddress.ip_address(ip.strip())
        except ValueError:
            return IpReputation(ip.strip(), "invalid")
        return IpReputation(str(address), self._category(address), self._intel.lists_containing(address))

    def _category(self, address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> str:
        if any(address.version == n.version and address in n for n in self._DOCUMENTATION):
            return "documentation"
        if address.is_loopback:
            return "loopback"
        if address.is_link_local:
            return "link-local"
        if address.is_private:
            return "private"
        if address.is_multicast or address.is_reserved or address.is_unspecified:
            return "reserved"
        return "public"
