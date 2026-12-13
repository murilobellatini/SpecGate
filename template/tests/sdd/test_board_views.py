"""The board's views are built by API, never copied, on every kind of GitHub (SPEC v0.35.1 of the kit)."""

import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
for folder in ("setup", "lib"):
    sys.path.insert(0, str(root / "scripts" / folder))
import board_views  # noqa: E402

FIELDS = [{"id": 10, "name": "Title"}, {"id": 11, "name": "Status"}, {"id": 12, "name": "Priority"}, {"id": 13, "name": "Waiting on"}]


class FakeGh:
    """A fake gh for one kind of host: github.com or Enterprise Cloud (all APIs), Server 3.20+ (no GraphQL view
    mutations), or an older Server (no REST views either). Records every call."""

    def __init__(self, host: str, owner_type: str = "Organization") -> None:
        """Remember the kind of host and the owner type; start with only the default view."""
        self.host, self.owner_type, self.calls, self.views = host, owner_type, [], ["View 1"]

    def __call__(self, *args: str, body: dict | None = None) -> str:
        """Answer like gh would on this host, or raise RuntimeError like run_gh does."""
        self.calls.append((args, body))
        path = args[-1] if args[:2] != ("api", "-X") else args[3]
        if args == ("api", "graphql", "--input", "-"):
            return self.graphql(body or {})
        if path.startswith("users/") and "/projectsV2" not in path:
            return json.dumps({"type": self.owner_type})
        if self.host == "old-server":
            raise RuntimeError("HTTP 404: Not Found")
        if path.endswith("/views"):
            self.views.append((body or {})["name"])
            return "{}"
        return json.dumps(FIELDS)

    def graphql(self, body: dict) -> str:
        """Read views anywhere; delete a view only where the GraphQL view mutations exist."""
        if "deleteProjectV2View" in body["query"]:
            if self.host != "cloud":
                raise RuntimeError("Field 'deleteProjectV2View' doesn't exist on type 'Mutation'")
            self.views.remove("View 1")
            return "{}"
        nodes = [{"id": f"V{i}", "name": n} for i, n in enumerate(self.views)]
        return json.dumps({"data": {"repositoryOwner": {"projectV2": {"views": {"nodes": nodes}}}}})


def rest_paths(gh: FakeGh) -> list[str]:
    """Return the REST paths of the view posts, in order."""
    return [args[3] for args, _ in gh.calls if args[:2] == ("api", "-X")]


def test_views_built_in_order() -> None:
    """AC6: github.com and Enterprise Cloud: Backlog then Board on orgs/ORG, then View 1 deleted; a second run adds nothing."""
    gh = FakeGh("cloud")
    done = board_views.build("acme", 4, gh, "https://corp.ghe.com")
    assert done == ["view created: Backlog", "view created: Board", "view deleted: View 1"]
    assert rest_paths(gh) == ["orgs/acme/projectsV2/4/views"] * 2
    board = next(b for a, b in gh.calls if b and b.get("name") == "Board")
    assert board["layout"] == "board" and board["vertical_group_by"] == [11]
    assert board_views.build("acme", 4, gh, "https://corp.ghe.com") == []


def test_personal_owner_uses_users_path() -> None:
    """AC6: a board of a personal account goes to users/LOGIN (the numeric id gives 404, tested live)."""
    gh = FakeGh("cloud", "User")
    board_views.build("jdoe", 2, gh, "https://github.com")
    assert rest_paths(gh) == ["users/jdoe/projectsV2/2/views"] * 2


def test_server_320_keeps_view_1_with_a_note() -> None:
    """AC7: Server 3.20+: views by REST; GraphQL cannot delete View 1, so it says to delete it by hand."""
    gh = FakeGh("server-3.20")
    done = board_views.build("acme", 4, gh, "https://git.example.com")
    assert done[:2] == ["view created: Backlog", "view created: Board"]
    assert "delete View 1 by hand" in done[2]


def test_failed_views_print_steps() -> None:
    """AC7: an older Server has no views API: the four steps print with the board URL, nothing raises."""
    done = board_views.build("acme", 4, FakeGh("old-server"), "https://git.example.com")
    assert done[0].startswith("views not built")
    steps = done[1]
    assert "1. Open the board: https://git.example.com/orgs/acme/projects/4" in steps
    assert "4. In Board, set Column by: Status" in steps
