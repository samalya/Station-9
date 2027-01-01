"""Synthetic unit tests; not Tempe-specific validation."""
import unittest
from route_model import score_call, first_available, sum_scores
class RouteModelTests(unittest.TestCase):
    def test_always_available(self):
        s=score_call([300,600],[1,1],180)
        self.assertAlmostEqual(s.expected_minutes_saved,2)
        self.assertEqual(s.expected_calls_1min,1)
        self.assertEqual(s.expected_calls_2min,1)
    def test_busy_first_crew(self):
        s=score_call([300,600],[0,1],180)
        self.assertAlmostEqual(s.expected_minutes_saved,7)
    def test_conditional_probabilities(self):
        p=first_available([300,600],[.5,.5])
        self.assertAlmostEqual(p[0][1],2/3)
        self.assertAlmostEqual(p[1][1],1/3)
    def test_new_station_cannot_make_individual_drive_slower_in_analytic_kernel(self):
        self.assertEqual(score_call([200],[1],300).expected_minutes_saved,0)
    def test_delay_changes_threshold(self):
        s=score_call([300],[1],180,new_departure_seconds=5)
        self.assertEqual(s.expected_calls_1min,1)
        self.assertEqual(s.expected_calls_2min,0)
    def test_aggregate(self):
        s=sum_scores([score_call([300],[1],180),score_call([300],[1],240)])
        self.assertEqual(s.expected_minutes_saved,3)
        self.assertEqual(s.expected_calls_1min,2)
        self.assertEqual(s.expected_calls_2min,1)
    def test_zero_existing_availability(self):
        with self.assertRaises(ValueError):score_call([300],[0],180)
if __name__=="__main__":unittest.main()
