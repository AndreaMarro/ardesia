import copy
import unittest
from budget_readiness import budget_readiness

def policies():
    return [dict(scopeType=t, scopeId=i, status="ok", paused=False,
                 hardStopEnabled=True, isActive=True, unpricedUsagePolicy="block",
                 unpricedEventCount=0, pendingRunCount=2, remainingAmount="644.23856",
                 reservationCents="0") for t, i in [("company", "c"), ("project", "p"), ("agent", "a")]]

class BudgetReadinessTests(unittest.TestCase):
    def test_pending_receipts_do_not_create_spurious_gate(self):
        self.assertTrue(budget_readiness(policies(), "c", "p", "a")["ready"])
    def test_actual_blocking_event_holds(self):
        p = policies(); p[0]["unpricedEventCount"] = 1
        self.assertFalse(budget_readiness(p, "c", "p", "a")["ready"])
    def test_missing_policy_holds(self):
        self.assertFalse(budget_readiness(policies()[1:], "c", "p", "a")["ready"])
    def test_disabled_hard_stop_holds(self):
        p = policies(); p[1]["hardStopEnabled"] = False
        self.assertFalse(budget_readiness(p, "c", "p", "a")["ready"])
    def test_uncertainty_allowance_is_preserved(self):
        p = policies(); p[1]["remainingAmount"] = "118.29"
        self.assertFalse(budget_readiness(p, "c", "p", "a")["ready"])
        p[1]["remainingAmount"] = "118.30"
        self.assertTrue(budget_readiness(p, "c", "p", "a")["ready"])
    def test_live_reservations_are_also_deducted(self):
        p = policies(); p[1]["remainingAmount"] = "120"; p[1]["reservationCents"] = "2"
        self.assertFalse(budget_readiness(p, "c", "p", "a")["ready"])
    def test_unknown_or_nonfinite_money_holds(self):
        for value in (None, "NaN", "Infinity", "-1"):
            p = policies(); p[1]["remainingAmount"] = value
            self.assertFalse(budget_readiness(p, "c", "p", "a")["ready"])
    def test_snapshot_is_not_admission(self):
        self.assertTrue(budget_readiness(policies(), "c", "p", "a")["nativeAdmissionStillRequired"])

if __name__ == "__main__": unittest.main()
