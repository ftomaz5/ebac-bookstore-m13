"""Request a Render deploy for exactly the GitHub revision that passed CI."""
import os
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def deploy_url(hook, revision):
    parsed = urlsplit(hook)
    query = parse_qsl(parsed.query, keep_blank_values=True)
    if (
        parsed.scheme != "https"
        or parsed.netloc != "api.render.com"
        or not re.fullmatch(r"/deploy/srv-[a-z0-9]+", parsed.path)
        or parsed.fragment
        or len(query) != 1
        or query[0][0] != "key"
        or not query[0][1]
        or not re.fullmatch(r"[a-f0-9]{40}", revision)
    ):
        raise ValueError("Invalid Render deploy hook or GitHub revision.")
    return urlunsplit(parsed._replace(query=urlencode([*query, ("ref", revision)])))


def request_deploy(hook, revision):
    request = Request(deploy_url(hook, revision), method="POST", data=b"")
    with build_opener(NoRedirect()).open(request, timeout=30) as response:
        if not 200 <= response.status < 300:
            raise RuntimeError("Render did not accept the deploy.")


if __name__ == "__main__":
    try:
        request_deploy(os.environ["RENDER_DEPLOY_HOOK"], os.environ["GITHUB_SHA"])
    except Exception:
        # Do not print HTTP errors; their URL can include the deploy hook key.
        raise SystemExit("Render deploy request failed. Check the secret and Render Events.") from None
    print("Render accepted the deploy request. Verify the release in Render Events.")
