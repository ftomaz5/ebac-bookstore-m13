import unittest
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

from request_render_deploy import deploy_url, request_deploy


class RenderDeployTests(unittest.TestCase):
    hook = "https://api.render.com/deploy/srv-demo123?key=fake"
    revision = "a" * 40

    def test_posts_only_the_tested_commit(self):
        with patch("request_render_deploy.build_opener") as build:
            response = MagicMock(status=202)
            build.return_value.open.return_value.__enter__.return_value = response
            request_deploy(self.hook, self.revision)
            request = build.return_value.open.call_args.args[0]
        self.assertEqual(request.method, "POST")
        self.assertEqual(
            parse_qs(urlsplit(request.full_url).query),
            {"key": ["fake"], "ref": [self.revision]},
        )

    def test_rejects_hook_for_other_hosts_or_without_key(self):
        for invalid in ("", self.hook.replace("api.render.com", "example.com"),
                        self.hook.replace("key=fake", "key="), self.hook + "&ref=latest"):
            with self.subTest(hook=invalid), self.assertRaises(ValueError):
                deploy_url(invalid, self.revision)

    def test_rejects_branch_name_instead_of_commit(self):
        with self.assertRaises(ValueError):
            deploy_url(self.hook, "main")
