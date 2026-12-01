#!/usr/bin/env python3
"""Find and rank nutrition/dietetics YouTube channels via YouTube Data API v3.

Requires an API key in YOUTUBE_API_KEY. Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

API = "https://www.googleapis.com/youtube/v3"
DEFAULT_QUERIES = [
    'registered dietitian nutrition',
    'dietitian evidence based nutrition',
    'nutritionist meal planning',
    'sports dietitian nutrition',
    'PCOS dietitian nutrition',
    'gut health dietitian nutrition',
    'IBS dietitian nutrition',
    'women health dietitian nutrition',
    'menopause nutrition dietitian',
    'pediatric dietitian nutrition',
    'diabetes dietitian nutrition',
    'intuitive eating dietitian',
    'nutrition dietitian food relationship',
    'clinical nutrition dietitian',
]

# Points are intentionally transparent and editable. API data cannot verify credentials.
CORE_TERMS = {
    "dietitian": 9, "dietitian nutritionist": 10, "registered dietitian": 12,
    "nutritionist": 5, "nutrition": 3, "dietetics": 7, "rdn": 7,
}
FOCUS_TERMS = {
    "evidence based": 5, "evidence-based": 5, "clinical nutrition": 5,
    "sports nutrition": 4, "sports dietitian": 5, "gut health": 3,
    "pcos": 3, "ibs": 3, "menopause": 3, "pediatric": 3,
    "diabetes": 3, "meal plan": 2, "intuitive eating": 3,
    "nutrition science": 4, "weight loss": 1,
}
CREDENTIAL_TERMS = {"rd": 4, "rdn": 6, "ms, rd": 6, "msc": 3, "phd": 3, "licensed": 3}


def api_get(resource: str, params: dict, key: str) -> dict:
    params = {**params, "key": key}
    url = f"{API}/{resource}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "nutrition-channel-finder/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(body).get("error", {}).get("message", body)
        except json.JSONDecodeError:
            detail = body
        raise RuntimeError(f"YouTube API returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {exc.reason}") from exc


def parse_date(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def match_points(text: str, terms: dict[str, int]) -> tuple[int, list[str]]:
    lowered = text.casefold()
    found = [term for term in terms if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", lowered)]
    # Cap each group so one keyword-stuffed description cannot dominate.
    return min(sum(terms[t] for t in found), 24), found


def main() -> int:
    parser = argparse.ArgumentParser(description="Find and rank nutrition-related YouTube channels.")
    parser.add_argument("--out", default="nutrition_youtube_leads.csv", help="Output CSV filename")
    parser.add_argument("--queries", help="Optional UTF-8 text file: one YouTube search phrase per line")
    parser.add_argument("--region", default="US", help="YouTube region code, e.g. US, GB, CA, AU")
    parser.add_argument("--language", default="en", help="Preferred result language code")
    parser.add_argument("--months", type=int, default=18, help="Only search videos published within this many months; 0 disables")
    parser.add_argument("--per-query", type=int, default=25, help="Results per phrase (1-50); more results consume more quota")
    parser.add_argument("--min-score", type=int, default=8, help="Minimum relevance score to include")
    args = parser.parse_args()

    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        print("Set YOUTUBE_API_KEY to a YouTube Data API v3 key first.", file=sys.stderr)
        return 2
    if not 1 <= args.per_query <= 50:
        parser.error("--per-query must be between 1 and 50")
    queries = DEFAULT_QUERIES
    if args.queries:
        queries = [line.strip() for line in Path(args.queries).read_text(encoding="utf-8").splitlines()
                   if line.strip() and not line.lstrip().startswith("#")]
    if not queries:
        parser.error("No search phrases provided")
    if len(queries) > 100:
        parser.error("YouTube's default quota allows up to 100 search.list calls per day; use at most 100 phrases")

    cutoff = None
    if args.months > 0:
        now = dt.datetime.now(dt.timezone.utc)
        cutoff = (now - dt.timedelta(days=30 * args.months)).isoformat(timespec="seconds").replace("+00:00", "Z")

    # Gather candidate channels from recent videos, retaining video evidence per channel.
    candidates: dict[str, dict] = {}
    for idx, query in enumerate(queries, start=1):
        params = {
            "part": "snippet", "type": "video", "q": query,
            "maxResults": args.per_query, "order": "relevance",
            "regionCode": args.region.upper(), "relevanceLanguage": args.language,
        }
        if cutoff:
            params["publishedAfter"] = cutoff
        result = api_get("search", params, key)
        for item in result.get("items", []):
            snippet = item.get("snippet", {})
            channel_id = snippet.get("channelId")
            if not channel_id:
                continue
            record = candidates.setdefault(channel_id, {"queries": set(), "videos": {}})
            record["queries"].add(query)
            video_id = item.get("id", {}).get("videoId")
            if video_id:
                published = snippet.get("publishedAt", "")
                previous = record["videos"].get(video_id)
                if previous is None or published > previous["publishedAt"]:
                    record["videos"][video_id] = {
                        "title": snippet.get("title", ""), "publishedAt": published,
                        "url": f"https://www.youtube.com/watch?v={video_id}",
                    }
        print(f"[{idx}/{len(queries)}] searched: {query}", file=sys.stderr)
        time.sleep(0.05)

    ids = list(candidates)
    channel_rows = {}
    for start in range(0, len(ids), 50):
        result = api_get("channels", {
            "part": "snippet,statistics", "id": ",".join(ids[start:start + 50]),
        }, key)
        for channel in result.get("items", []):
            channel_rows[channel["id"]] = channel

    rows = []
    now = dt.datetime.now(dt.timezone.utc)
    for channel_id, evidence in candidates.items():
        channel = channel_rows.get(channel_id)
        if not channel:
            continue
        snippet = channel.get("snippet", {})
        stats = channel.get("statistics", {})
        title = snippet.get("title", "")
        description = snippet.get("description", "")
        video_titles = " ".join(v["title"] for v in evidence["videos"].values())
        title_score, title_hits = match_points(title, CORE_TERMS)
        desc_score, desc_hits = match_points(description, CORE_TERMS)
        focus_score, focus_hits = match_points(title + " " + description + " " + video_titles, FOCUS_TERMS)
        credential_score, credential_hits = match_points(title + " " + description, CREDENTIAL_TERMS)
        recent_videos = sorted(evidence["videos"].values(), key=lambda v: v["publishedAt"], reverse=True)
        latest = parse_date(recent_videos[0]["publishedAt"]) if recent_videos else None
        recency_score = 0
        if latest:
            days_old = max(0, (now - latest).days)
            recency_score = 15 if days_old <= 30 else 10 if days_old <= 90 else 5 if days_old <= 180 else 1
        repeated_query_score = min(len(evidence["queries"]) * 2, 12)
        try:
            subs = int(stats.get("subscriberCount", 0))
        except (TypeError, ValueError):
            subs = 0
        # Favor plausible independent creators a little; never use audience size as a hard filter.
        size_adjustment = 4 if 1000 <= subs <= 500000 else (-3 if subs > 2000000 else 0)
        score = title_score + desc_score + focus_score + credential_score + recency_score + repeated_query_score + size_adjustment
        if score < args.min_score:
            continue
        rows.append({
            "score": score,
            "channel_name": title,
            "channel_url": f"https://www.youtube.com/channel/{channel_id}",
            "channel_id": channel_id,
            "country": snippet.get("country", ""),
            "subscribers": subs,
            "videos": stats.get("videoCount", ""),
            "views": stats.get("viewCount", ""),
            "matched_searches": " | ".join(sorted(evidence["queries"])),
            "relevance_signals": ", ".join(dict.fromkeys(title_hits + desc_hits + focus_hits + credential_hits)),
            "recent_video_count_found": len(recent_videos),
            "latest_matching_video_date": recent_videos[0]["publishedAt"] if recent_videos else "",
            "latest_matching_video_title": recent_videos[0]["title"] if recent_videos else "",
            "latest_matching_video_url": recent_videos[0]["url"] if recent_videos else "",
            "business_contact": "",  # Not exposed by the public YouTube Data API.
            "review_notes": "Manually verify credentials, editing gap, business fit, and public contact.",
        })
    rows.sort(key=lambda row: (row["score"], row["subscribers"]), reverse=True)
    fields = list(rows[0].keys()) if rows else [
        "score", "channel_name", "channel_url", "channel_id", "country", "subscribers", "videos", "views",
        "matched_searches", "relevance_signals", "recent_video_count_found", "latest_matching_video_date",
        "latest_matching_video_title", "latest_matching_video_url", "business_contact", "review_notes",
    ]
    output = Path(args.out)
    with output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} ranked channels to {output.resolve()}")
    print("Note: results are leads to review, not verified people or endorsements.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)
