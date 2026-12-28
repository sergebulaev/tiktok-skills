"""Unit tests for lib/apify_client.py read methods and normalizers (no live calls)."""
from __future__ import annotations

import unittest
from unittest.mock import patch

from lib.apify_client import (
    ApifyClient,
    PROFILE,
    SOUNDS,
    TRANSCRIPT,
    TRENDING_HASHTAGS,
    _profile,
    _sound,
    _transcript,
    _trending_hashtag,
)


class ApifyClientExtendedReadsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = ApifyClient(token="test-token")

    def test_fetch_sound_normalizes_and_caches(self) -> None:
        sample = [{
            "clipId": "7439295283975702544",
            "title": "luther",
            "author": "Kendrick Lamar",
            "userCount": 42100,
            "durationSeconds": 30,
            "isOriginal": False,
            "isCommerceMusic": True,
            "soundUrl": "https://www.tiktok.com/music/luther-7439295283975702544",
        }]
        with patch.object(self.client, "_run", return_value=sample) as mock_run:
            first = self.client.fetch_sound("https://www.tiktok.com/music/luther-7439295283975702544")
            second = self.client.fetch_sound("https://www.tiktok.com/music/luther-7439295283975702544")

        self.assertEqual(mock_run.call_count, 1)
        mock_run.assert_called_once_with(
            SOUNDS,
            {
                "soundUrls": ["https://www.tiktok.com/music/luther-7439295283975702544"],
                "outputMode": "sounds",
                "maxSounds": 1,
            },
        )
        self.assertEqual(first, second)
        self.assertEqual(first["usage_count"], 42100)
        self.assertTrue(first["is_commerce"])

    def test_fetch_trending_sounds(self) -> None:
        sample = [{
            "clipId": "111",
            "title": "rising beat",
            "author": "dj",
            "userCount": 3200,
            "chart": "viral50",
            "chartRank": 4,
            "chartTrend": "up",
            "shareUrl": "https://www.tiktok.com/music/rising-111",
        }]
        with patch.object(self.client, "_run", return_value=sample) as mock_run:
            rows = self.client.fetch_trending_sounds(chart="viral50", max_items=10)

        mock_run.assert_called_once_with(
            SOUNDS,
            {"trendingCharts": ["viral50"], "outputMode": "sounds", "maxSounds": 10},
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["chart_rank"], 4)
        self.assertEqual(rows[0]["url"], "https://www.tiktok.com/music/rising-111")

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
            },
        )
        self.assertEqual(rows[0]["name"], "citytastetest")
        self.assertEqual(rows[0]["trend_stage"], "rising")

    def test_fetch_profile_strips_at_and_handles_not_found(self) -> None:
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

    def test_fetch_video_transcript(self) -> None:
        sample = [{
            "videoId": "7720301765698047254",
            "url": "https://www.tiktok.com/@ryanair/video/7720301765698047254",
            "author": "ryanair",
            "hook": "Ryan explains seat pockets",
            "transcript": "Ryan explains seat pockets\nSeat pockets are icky",
            "language": "en",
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

    def test_normalizers_accept_empty_dicts(self) -> None:
        for fn in (_sound, _trending_hashtag, _profile, _transcript):
            self.assertIsInstance(fn({}), dict)


if __name__ == "__main__":
    unittest.main()
