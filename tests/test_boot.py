from testcontainers.core.container import DockerContainer

from src.config import Config
from tests.conftest import adb_shell


class TestBoot:
    """The built image boots in the emulator and carries our product layer."""

    def test_boot_completes(self, emulator: DockerContainer) -> None:
        """Android reports boot completed."""
        # arrange / act: the fixture boots the image
        # assert
        assert adb_shell(emulator, "getprop", "sys.boot_completed") == "1"

    def test_product_layer_is_in_the_image(
        self, emulator: DockerContainer, config: Config
    ) -> None:
        """vendor/<product> made it into the build."""
        # arrange / act: the fixture boots the image
        # assert
        assert adb_shell(emulator, "getprop", "ro.rom.product") == config.product
