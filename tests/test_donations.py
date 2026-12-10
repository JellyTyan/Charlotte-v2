import datetime
import unittest


def calculate_donation_progress(old_stars: int, stars: int) -> tuple[int, int, int]:
    """
    Mirror of the core logic in add_donation_stars:
    Returns (new_stars, earned_months, progress)
    """
    new_stars = old_stars + stars
    old_milestones = old_stars // 100
    new_milestones = new_stars // 100
    earned_months = new_milestones - old_milestones
    progress = new_stars % 100
    return new_stars, earned_months, progress


def calculate_refund_progress(old_stars: int, stars: int) -> tuple[int, int, int]:
    """
    Mirror of the core logic in refund_donation_stars:
    Returns (new_stars, lost_months, progress)
    """
    new_stars = max(0, old_stars - stars)
    old_milestones = old_stars // 100
    new_milestones = new_stars // 100
    lost_months = max(0, old_milestones - new_milestones)
    progress = new_stars % 100
    return new_stars, lost_months, progress


class TestCumulativeDonations(unittest.TestCase):
    def test_milestone_incremental(self):
        # 0 -> 10 stars
        new_stars, earned_months, progress = calculate_donation_progress(0, 10)
        self.assertEqual(new_stars, 10)
        self.assertEqual(earned_months, 0)
        self.assertEqual(progress, 10)

        # 10 -> 50 (+40)
        new_stars, earned_months, progress = calculate_donation_progress(new_stars, 40)
        self.assertEqual(new_stars, 50)
        self.assertEqual(earned_months, 0)
        self.assertEqual(progress, 50)

        # 50 -> 100 (+50) -> earns 1 month
        new_stars, earned_months, progress = calculate_donation_progress(new_stars, 50)
        self.assertEqual(new_stars, 100)
        self.assertEqual(earned_months, 1)
        self.assertEqual(progress, 0)

        # 100 -> 350 (+250) -> earns 2 months, 50 progress
        new_stars, earned_months, progress = calculate_donation_progress(new_stars, 250)
        self.assertEqual(new_stars, 350)
        self.assertEqual(earned_months, 2)
        self.assertEqual(progress, 50)

    def test_single_large_donation(self):
        # 0 -> 300 stars (3 months, 0 progress)
        new_stars, earned_months, progress = calculate_donation_progress(0, 300)
        self.assertEqual(new_stars, 300)
        self.assertEqual(earned_months, 3)
        self.assertEqual(progress, 0)

    def test_refund_logic(self):
        # User has 150 stars (1 milestone earned, 50 progress)
        # Refund 60 stars -> 90 stars (lost 1 milestone, 90 progress)
        new_stars, lost_months, progress = calculate_refund_progress(150, 60)
        self.assertEqual(new_stars, 90)
        self.assertEqual(lost_months, 1)
        self.assertEqual(progress, 90)

        # User has 90 stars, refund 10 stars -> 80 stars (0 lost milestones)
        new_stars, lost_months, progress = calculate_refund_progress(90, 10)
        self.assertEqual(new_stars, 80)
        self.assertEqual(lost_months, 0)
        self.assertEqual(progress, 80)

    def test_date_vs_datetime_formatting(self):
        # Ensure strftime works on both date and datetime objects
        date_obj = datetime.date(2026, 10, 15)
        dt_obj = datetime.datetime(2026, 10, 15, 12, 0, 0)

        self.assertEqual(date_obj.strftime("%d.%m.%Y"), "15.10.2026")
        self.assertEqual(dt_obj.strftime("%d.%m.%Y"), "15.10.2026")


if __name__ == "__main__":
    unittest.main()
