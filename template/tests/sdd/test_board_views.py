"""The board's views are built by API, never copied, on every kind of GitHub (SPEC v0.35.1 of the kit)."""

import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
for folder in ("setup", "lib"):
    sys.path.insert(0, str(root / "scripts" / folder))
import board_views  # noqa: E402

NAMES = ("Title", "Assignees", "Status", "Linked pull requests", "Sub-issues progress", "Created", "Updated", "Package", "Waiting on", "Priority", "Skipped")


class FakeGh:
    """A fake gh for one kind of host: github.com or Enterprise Cloud ("cloud", all APIs), Server 3.20+ ("server-3.20",
    REST views but no GraphQL view or workflow mutations), or an older Server ("old-server", no views API). Records calls."""

    def __init__(self, host: str, owner_type: str = "Organization", workflows: tuple = (("Auto-add sub-issues to project", True),)) -> None:
        """Remember the kind of host, the owner type and the workflows; start with only the default view."""
        self.host, self.owner_type, self.calls, self.views = host, owner_type, [], ["View 1"]
        self.workflows = [{"id": f"W{i}", "name": n, "enabled": on} for i, (n, on) in enumerate(workflows)]

    def __call__(self, *args: str, body: dict | None = None) -> str:
        """Answer like gh would on this host, or raise RuntimeError like run_gh does."""
        self.calls.append((args, body))
        if args == ("api", "graphql", "--input", "-"):
            return self.graphql((body or {})["query"])
        path = args[3] if args[:2] == ("api", "-X") else args[-1]
        if path.startswith("users/") and "/projectsV2" not in path:
            return json.dumps({"type": self.owner_type})
        if self.host == "old-server":
            raise RuntimeError("HTTP 404: Not Found")
        hidden = {i for i, n in enumerate(NAMES) if n in ("Created", "Updated")}
        if set((body or {}).get("visible_fields", [])) & hidden:
            raise RuntimeError("Field validation errors (HTTP 400)")
        self.views.append((body or {})["name"])
        return json.dumps({"node_id": f"PVTV_{len(self.views)}"})

    def graphql(self, query: str) -> str:
        """Read the board anywhere; the view and workflow mutations exist only on github.com and Enterprise Cloud."""
        if "mutation" in query and self.host != "cloud":
            raise RuntimeError("Field doesn't exist on type 'Mutation'")
        if "deleteProjectV2View" in query:
            self.views.remove("View 1")
        if "mutation" in query:
            return "{}"
        fields = [{"id": f"F{i}", "databaseId": i, "name": n} for i, n in enumerate(NAMES)]
        project = {"views": {"nodes": [{"id": f"V{i}", "name": n} for i, n in enumerate(self.views)]}, "fields": {"nodes": fields}, "workflows": {"nodes": self.workflows}}
        return json.dumps({"data": {"repositoryOwner": {"projectV2": project}}})


def rest_paths(gh: FakeGh) -> list[str]:
    """Return the REST paths of the view posts, in order."""
    return [args[3] for args, _ in gh.calls if args[:2] == ("api", "-X")]


def mutations(gh: FakeGh) -> list[str]:
    """Return the names of the GraphQL mutations sent, in order."""
    return [b["query"].split("(input")[0].split("{")[-1] for a, b in gh.calls if b and "mutation" in b.get("query", "")]


def test_views_built_in_order() -> None:
    """AC6: github.com and Enterprise Cloud: Backlog then Board on orgs/ORG with the definition's filter, sort and columns,
    Created and Updated shown by GraphQL, View 1 deleted; a second run adds nothing."""
    gh = FakeGh("cloud")
    done = board_views.build("acme", 4, gh, "https://corp.ghe.com")
    assert done == ["view created: Backlog", "view fields set: Backlog", "view created: Board", "view deleted: View 1"]
    assert rest_paths(gh) == ["orgs/acme/projectsV2/4/views"] * 2
    backlog, board = (b for a, b in gh.calls if a[:2] == ("api", "-X"))
    assert backlog["filter"] == "status:Backlog" and backlog["sort_by"] == [[NAMES.index("Priority"), "asc"], [NAMES.index("Package"), "asc"]]
    assert board["layout"] == "board" and board["filter"] == "-status:Backlog" and board["vertical_group_by"] == [NAMES.index("Status")]
    assert mutations(gh) == ["updateProjectV2View", "deleteProjectV2View"]
    assert board_views.build("acme", 4, gh, "https://corp.ghe.com") == []


def test_new_board_matches_workflows() -> None:
    """AC9: on a new board, a workflow that is on but off in the template is removed; a missing one is named for the owner."""
    gh = FakeGh("cloud", workflows=(("Item closed", True), ("Auto-add sub-issues to project", False)))
    done = board_views.build("acme", 4, gh, "https://github.com", new=True)
    assert "workflow removed: Item closed" in done
    assert any("turn on the workflow 'Auto-add sub-issues to project'" in d for d in done)
    assert "deleteProjectV2Workflow" in mutations(gh)
    assert not [d for d in board_views.build("acme", 4, FakeGh("cloud", workflows=(("Item closed", True),)), "https://github.com") if "workflow" in d]


def test_personal_owner_uses_users_path() -> None:
    """AC6: a board of a personal account goes to users/LOGIN (the numeric id gives 404, tested live)."""
    gh = FakeGh("cloud", "User")
    board_views.build("jdoe", 2, gh, "https://github.com")
    assert rest_paths(gh) == ["users/jdoe/projectsV2/2/views"] * 2


def test_server_320_keeps_view_1_with_a_note() -> None:
    """AC7: Server 3.20+: views by REST; GraphQL cannot show Created and Updated or delete View 1, so it says what to do by hand."""
    gh = FakeGh("server-3.20")
    done = board_views.build("acme", 4, gh, "https://git.example.com")
    assert done[0] == "view created: Backlog" and "show Created, Updated by hand" in done[1]
    assert done[2] == "view created: Board" and "delete View 1 by hand" in done[3]


def test_failed_views_print_steps() -> None:
    """AC7: an older Server has no views API: the four steps print with the board URL, nothing raises."""
    done = board_views.build("acme", 4, FakeGh("old-server"), "https://git.example.com")
    assert done[0].startswith("views not built")
    steps = done[1]
    assert "1. Open the board: https://git.example.com/orgs/acme/projects/4" in steps
    assert "4. In Board, set Column by: Status" in steps
