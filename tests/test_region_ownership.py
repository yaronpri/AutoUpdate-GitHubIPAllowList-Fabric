import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import main


class RegionOwnershipTests(unittest.TestCase):
    def test_only_selected_regions_obsolete_entries_are_deleted(self):
        for region, neighbors in (
            ("westus", ("westus2", "westus3")),
            ("eastus", ("eastus2",)),
        ):
            with self.subTest(region=region):
                current_entries = [
                    {"id": "keep", "name": f"fabric.{region}-001",
                     "allowListValue": "192.0.2.0/24"},
                    {"id": "remove", "name": f"fabric.{region}-002",
                     "allowListValue": "198.51.100.0/24"},
                    {"id": "corporate", "name": "corporate-vpn",
                     "allowListValue": "203.0.113.0/24"},
                    {"id": "unnamed", "name": None,
                     "allowListValue": "203.0.113.0/24"},
                ]
                current_entries.extend(
                    {"id": neighbor, "name": f"fabric.{neighbor}-001",
                     "allowListValue": "203.0.113.0/24"}
                    for neighbor in neighbors
                )
                desired = [
                    {"ip": "192.0.2.0/24", "state": 0},
                    {"ip": "192.0.2.0/25", "state": 0},
                ]

                with (
                    patch.object(main, "get_enterprise_info", return_value={
                        "id": "enterprise-id", "name": "Example", "slug": "example",
                    }),
                    patch.object(main, "get_all_ip_allow_list_entries",
                                 return_value=current_entries),
                    patch.object(main, "delete_ip_from_allow_list",
                                 return_value={}) as delete,
                    patch.object(main, "add_ip_to_allow_list",
                                 return_value={}) as add,
                ):
                    main.update_github_ip_allowlist(
                        desired, "example", f"fabric.{region}", True,
                    )

                delete.assert_called_once_with("remove")
                add.assert_called_once_with(
                    "enterprise-id", "192.0.2.0/25", f"fabric.{region}-002",
                )


if __name__ == "__main__":
    unittest.main()
