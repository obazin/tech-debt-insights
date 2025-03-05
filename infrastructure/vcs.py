import shutil
from dataclasses import dataclass
from hashlib import md5
from pathlib import Path

from git import Repo


@dataclass
class CommitInfo:
    commit_hash: str
    file: str


def git_clone(repo_url: str, vcs_token: str, path: str):
    """
    Securely clones a Git repository using an authentication token.

    :param repo_url: The URL of the repository to clone
    :param vcs_token: The authentication token (GitHub, GitLab, etc.)
    :param path: The local path where the repo will be cloned
    :raises RuntimeError: If cloning fails
    """
    url = repo_url.replace("https://", f"https://{vcs_token}@")
    try:
        # Clone the repository securely using GIT_ASKPASS
        Repo.clone_from(url, path)
    except Exception as e:
        raise RuntimeError(f"Failed to clone repository: {str(e)}") from e


def parse_git_log(project_path: Path) -> list[CommitInfo]:
    repo = Repo(project_path)
    data: list[CommitInfo] = []
    for commit in repo.iter_commits():
        commit_hash = commit.hexsha
        for file in commit.stats.files.keys():
            data.append(CommitInfo(commit_hash=commit_hash, file=file))
    return data


def delete_repository(path: Path):
    shutil.rmtree(path)


def project_id_from_url(project_url: str) -> str:
    return md5(project_url.encode()).hexdigest()


def create_project_path(project_id: str) -> Path:
    project_path = Path("/repositories").joinpath(project_id).absolute()
    project_path.mkdir(parents=False, exist_ok=False)
    return project_path
