"""Unit tests for lib/apify_client.py read methods and normalizers (no live calls)."""
from __future__ import annotations

import unittest
from unittest.mock import patch

from lib.apify_client import (
    ApifyClient,
    PROFILE,
    TRANSCRIPT,
    TRENDING_HASHTAGS,
    _profile,
    _transcript,
    _trending_hashtag,
)


class ApifyClientExtendedReadsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = ApifyClient(token="test-token")

    def test_fetch_trending_hashtags(self) -> None:
        sample = [{
            "rank": 1,
            "hashtag_name": "citytastetest",
            "post_count": 663785,
            "video_views": 516063071,
            "trend_stage": "rising",
            "trend_momentum": 0.412,
            "peak_day": "2026-09-26",
            "industry_name": "Food & Beverage",
            "country_code": "US",
        }]
        with patch.object(self.client, "_run", return_value=sample) as mock_run:
            rows = self.client.fetch_trending_hashtags(
                country="US", industry="Food & Beverage", time_period="7",
                max_items=15, rising_only=True,
            )

        mock_run.assert_called_once_with(
            TRENDING_HASHTAGS,
            {
                "country": "US",
                "industry": "Food & Beverage",
                "timePeriod": "7",
                "maxResults": 15,
                "risingOnly": True,
                "allIndustryLists": False,
            },
        )
        self.assertEqual(rows[0]["name"], "citytastetest")
        self.assertEqual(rows[0]["trend_stage"], "rising")

    def test_all_industries_merges_every_list_and_caches(self) -> None:
        with patch.object(self.client, "_run", return_value=[]) as mock_run:
            self.client.fetch_trending_hashtags()
            self.client.fetch_trending_hashtags()

        self.assertEqual(mock_run.call_count, 1)
        self.assertTrue(mock_run.call_args.args[1]["allIndustryLists"])

    def test_fetch_profile_strips_at_and_handles_unread_rows(self) -> None:
        sample = [{
            "profile_status": "found",
            "username": "nasa",
            "display_name": "NASA",
            "bio": "Making the seemingly impossible, possible.",
            "bio_link": "https://nasa.gov",
            "follower_count": 1900000,
            "following_count": 23,
            "heart_count": 9800000,
            "video_count": 49,
            "verified": True,
            "is_private": False,
            "profile_url": "https://www.tiktok.com/@nasa",
        }]
        with patch.object(self.client, "_run", return_value=sample) as mock_run:
            prof = self.client.fetch_profile("@nasa")

        mock_run.assert_called_once_with(PROFILE, {"profiles": ["nasa"], "maxResults": 1})
        self.assertEqual(prof["display_name"], "NASA")
        self.assertEqual(prof["followers"], 1900000)

        with patch.object(self.client, "_run", return_value=[{"profile_status": "not_found", "username": "missing"}]):
            missing = self.client.fetch_profile("missing")
        self.assertIsNone(missing)

        with patch.object(self.client, "_run", return_value=[{"profile_status": "blocked", "username": "walled"}]):
            self.assertIsNone(self.client.fetch_profile("walled"))

    def test_fetch_video_transcript(self) -> None:
        sample = [{
            "videoId": "7720301765698047254",
            "url": "https://www.tiktok.com/@ryanair/video/7720301765698047254",
            "author": "ryanair",
            "hook": "Ryan explains seat pockets",
            "transcript": "Ryan explains seat pockets\nSeat pockets are icky",
            "language": "en",
            "captionLanguage": "es",
            "durationSeconds": 14,
        }]
        with patch.object(self.client, "_run", return_value=sample) as mock_run:
            tr = self.client.fetch_video_transcript(
                "https://www.tiktok.com/@ryanair/video/7720301765698047254",
                language="en",
            )

        mock_run.assert_called_once_with(
            TRANSCRIPT,
            {
                "videoUrls": ["https://www.tiktok.com/@ryanair/video/7720301765698047254"],
                "language": "en",
                "transcriptMode": "captions-only",
                "maxTranscripts": 1,
            },
        )
        self.assertEqual(tr["hook"], "Ryan explains seat pockets")
        self.assertEqual(tr["duration_seconds"], 14)
        self.assertEqual(tr["language"], "es")

    def test_video_without_captions_is_none(self) -> None:
        row = {"videoId": "1", "status": "no_transcribable_audio", "transcript": None, "hook": None}
        with patch.object(self.client, "_run", return_value=[row]):
            self.assertIsNone(self.client.fetch_video_transcript("https://www.tiktok.com/@a/video/1"))

    def test_missing_counts_stay_unknown(self) -> None:
        self.assertIsNone(_profile({})["followers"])
        self.assertIsNone(_trending_hashtag({})["posts"])

    def test_normalizers_accept_empty_dicts(self) -> None:
        for fn in (_trending_hashtag, _profile, _transcript):
            self.assertIsInstance(fn({}), dict)


if __name__ == "__main__":
    unittest.main()
