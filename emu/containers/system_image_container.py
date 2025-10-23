
import logging
import os

from emu.android_release_zip import SystemImageReleaseZip
from emu.platform_tools import PlatformTools
from emu.template_writer import TemplateWriter
from emu.containers.docker_container import DockerContainer
from emu.emu_downloads_menu import SysImgInfo


class SystemImageContainer(DockerContainer):
    def __init__(self, sort, repo="us-docker.pkg.dev/android-emulator-268719/images"):
        super().__init__(repo)
        self.system_image_zip = None
        self.system_image_info = None

        if isinstance(sort, SysImgInfo):
            self.system_image_info = sort
        else:
            self.system_image_zip = SystemImageReleaseZip(sort)
            assert "ro.build.version.incremental" in self.system_image_zip.props

    def _copy_adb_to(self, dest):
        """Find adb, or download it if needed."""
        logging.info("Retrieving platform-tools")
        tools = PlatformTools()
        tools.extract_adb(dest)

    def write(self, destination):
        # We do not really want to overwrite if the files already exist.
        # Make sure the destination directory is empty.
        if self.system_image_zip is None:
            logging.info("Downloading zip file to %s", destination)
            self.system_image_zip = SystemImageReleaseZip(
                self.system_image_info.download(destination)
            )

        writer = TemplateWriter(destination)
        self._copy_adb_to(destination)

        props = self.system_image_zip.props
        dest_zip = os.path.basename(self.system_image_zip.copy(destination))
        props["system_image_zip"] = dest_zip
        writer.write_template(
            "Dockerfile.system_image",
            props,
            rename_as="Dockerfile",
        )

    def image_name(self):
        if self.system_image_info:
            return self.system_image_info.image_name()
        if self.system_image_zip:
            return f"sys-{self.system_image_zip.api()}-{self.system_image_zip.short_tag()}-{self.system_image_zip.short_abi()}"

    def docker_tag(self):
        tag = None
        if self.system_image_zip:
            tag = self.system_image_zip.props.get("ro.build.version.incremental")

        if not tag and super().available():
            tag = self.image_labels().get("ro.build.version.incremental")

        return tag or "latest"

    def image_labels(self):
        if self.docker_image():
            return self.docker_image().labels
        return self.system_image_zip.props

    def depends_on(self):
        return "-"
