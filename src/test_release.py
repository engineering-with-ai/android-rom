from pathlib import Path

from src.config import load_config
import pytest
from pydantic import ValidationError

from src.release import GitlabEnv, release_files


class TestReleaseFiles:
    """release_files names what a release publishes."""

    def test_publishes_the_image_and_the_kernel(self, tmp_path: Path) -> None:
        """The ROM image and the kernel tarball are the release's files."""
        # arrange
        config = load_config()
        config.rom.dir = tmp_path
        # act
        files = release_files(config, "lineage-24.0-7")
        # assert
        assert [(f.package, f.path.name) for f in files] == [
            ("rom", "sdk_phone_x86_64-lineage-24.0-7.zip"),
            ("kernel", "kernel-6.12-lineage-24.0-7.tar.gz"),
        ]


class TestGitlabEnv:
    """GitlabEnv only sends the job token over https."""

    def test_rejects_a_non_https_api(self) -> None:
        """A file:// or http:// API URL fails before any request."""
        # arrange
        fields = {
            "project_id": "1",
            "commit_sha": "a",
            "pipeline_iid": "1",
            "job_token": "dummy",  # nosec B105 -- fake token
        }
        # act / assert
        with pytest.raises(ValidationError):
            GitlabEnv(api_url="file:///etc/passwd", **fields)
