import pytest

from socanalyst.detection.auth_rules import AdminAccountChange, RootShellViaSudo
from socanalyst.models import Action
from tests.detection.events import auth


@pytest.mark.parametrize("command", ["/bin/bash", "/usr/bin/su -", "/bin/sh -c id", "/usr/bin/zsh"])
def test_root_shell_via_sudo(command):
    assert RootShellViaSudo().matches(auth(1, Action.SUDO, user="ali", ip=None, target=command))


@pytest.mark.parametrize("command", ["/usr/bin/apt update", "/usr/bin/systemctl restart nginx", "/usr/bin/bashtop"])
def test_ordinary_sudo_commands_are_fine(command):
    assert not RootShellViaSudo().matches(auth(1, Action.SUDO, target=command))


@pytest.mark.parametrize("command", ["/usr/sbin/useradd -m backdoor", "/usr/sbin/usermod -aG sudo backdoor",
                                     "/usr/sbin/usermod -a -G wheel eve"])
def test_admin_account_change(command):
    assert AdminAccountChange().matches(auth(1, Action.SUDO, target=command))


def test_usermod_without_admin_group_is_fine():
    assert not AdminAccountChange().matches(auth(1, Action.SUDO, target="/usr/sbin/usermod -s /bin/zsh ali"))


def test_sudo_rules_ignore_other_actions():
    assert not RootShellViaSudo().matches(auth(1, Action.LOGIN_FAILED, target="/bin/bash"))


def test_alert_without_ip_names_the_user():
    alerts = RootShellViaSudo().detect([auth(1, Action.SUDO, user="ali", ip=None, target="/bin/bash")])

    assert alerts[0].reason == "A user opened a root shell through sudo: 1 line(s) from user ali"
    assert alerts[0].users == ("ali",)
