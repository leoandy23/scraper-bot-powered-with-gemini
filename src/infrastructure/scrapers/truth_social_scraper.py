import logging
import re
from datetime import datetime
from typing import Any

from curl_cffi import requests as curl_requests

from src.domain.entities.truth_post import TruthPost
from src.domain.exceptions import ScraperError
from src.domain.interfaces.i_post_scraper import IPostScraper

logger = logging.getLogger(__name__)

_HOMEPAGE = "https://truthsocial.com/"
_API_BASE = "https://truthsocial.com/api/v1"
_TRUMP_ACCOUNT_ID = "107780257626128497"

# Headers for the Cloudflare warm-up (visiting the homepage like a real browser)
_HOMEPAGE_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

# Headers for the JSON API call (XHR-style request)
_API_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": _HOMEPAGE,
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
}


class TruthSocialScraper(IPostScraper):
    """Fetches posts from TRUTH Social via its Mastodon-compatible public API.

    Cloudflare protects TRUTH Social and requires three session cookies
    (``__cflb``, ``__cf_bm``, ``_cfuvid``) that are only issued after a real
    browser-like request to the homepage. This scraper performs that warm-up
    automatically on first use, using ``curl_cffi`` to impersonate Chrome's
    TLS fingerprint. Subsequent calls reuse the same session and cookies.

    No authentication credentials are required.
    HTML tags are stripped from post content automatically.
    """

    def __init__(
        self,
        account_id: str = _TRUMP_ACCOUNT_ID,
        timeout: int = 15,
    ) -> None:
        self._endpoint = f"{_API_BASE}/accounts/{account_id}/statuses"
        self._timeout = timeout
        self._session = curl_requests.Session()
        self._warmed_up = False

    def get_latest_post(self) -> TruthPost:
        """Fetch the single most recent original post (no replies, no reblogs).

        Raises:
            ScraperError: If the request fails or the response is empty.
        """
        posts = self.get_posts(limit=1)
        if not posts:
            raise ScraperError("No posts found for this account.")
        return posts[0]

    def get_posts(self, limit: int = 10) -> list[TruthPost]:
        """Fetch the most recent N original posts in reverse chronological order.

        Args:
            limit: Maximum number of posts to return.

        Raises:
            ScraperError: If the HTTP request fails or returns a non-2xx status.
        """
        self._ensure_warmed_up()

        params = {
            "limit": limit,
            "exclude_replies": "true",
            "exclude_reblogs": "true",
        }
        try:
            response = self._session.get(
                self._endpoint,
                params=params,
                headers=_API_HEADERS,
                impersonate="chrome",
                timeout=self._timeout,
            )
            response.raise_for_status()
            data: list[dict[str, Any]] = response.json()
            return [self._parse_post(item) for item in data[:limit]]
        except Exception as exc:
            raise ScraperError(
                f"Failed to fetch posts from TRUTH Social: {exc}"
            ) from exc

    # ------------------------------------------------------------------ #
    # Private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _ensure_warmed_up(self) -> None:
        """Visit the homepage once to obtain Cloudflare session cookies.

        Cloudflare issues ``__cflb``, ``__cf_bm``, and ``_cfuvid`` cookies only
        after a legitimate-looking browser request to the root domain. Without
        these cookies, all API calls return 403 Forbidden.
        """
        if self._warmed_up:
            return
        try:
            self._session.get(
                _HOMEPAGE,
                headers=_HOMEPAGE_HEADERS,
                impersonate="chrome",
                timeout=self._timeout,
            )
            self._warmed_up = True
            logger.debug("TruthSocialScraper: Cloudflare warm-up completed.")
        except Exception as exc:
            logger.warning("TruthSocialScraper: warm-up request failed — %s", exc)
            # Non-fatal: attempt the API call anyway

    def _parse_post(self, data: dict[str, Any]) -> TruthPost:
        return TruthPost(
            id=data["id"],
            content=self._strip_html(data.get("content", "")),
            author=data.get("account", {}).get("username", "unknown"),
            created_at=datetime.fromisoformat(
                data["created_at"].replace("Z", "+00:00")
            ),
            url=data.get("url", ""),
            likes_count=data.get("favourites_count", 0),
            reblogs_count=data.get("reblogs_count", 0),
            replies_count=data.get("replies_count", 0),
        )

    @staticmethod
    def _strip_html(html: str) -> str:
        """Remove HTML tags and normalize whitespace from post content."""
        without_tags = re.sub(r"<[^>]+>", " ", html)
        return re.sub(r"\s+", " ", without_tags).strip()
