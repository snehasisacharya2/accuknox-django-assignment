from threading import get_ident

from django.db import transaction
from django.dispatch import Signal
from django.test import SimpleTestCase, TransactionTestCase

from .models import AuditEntry, Sample
from .rectangle import Rectangle


class SignalDispatchTests(SimpleTestCase):
    def test_send_waits_until_the_synchronous_receiver_finishes(self):
        signal = Signal()
        events = []

        def receiver(sender, **kwargs):
            events.append("receiver started")
            events.append("receiver finished")

        signal.connect(receiver)
        events.append("before send")
        signal.send(sender=self.__class__)
        events.append("after send")

        self.assertEqual(
            events,
            ["before send", "receiver started", "receiver finished", "after send"],
        )

    def test_synchronous_receiver_runs_in_the_callers_thread(self):
        signal = Signal()

        def receiver(sender, **kwargs):
            return get_ident()

        signal.connect(receiver)
        caller_thread = get_ident()
        self.assertEqual(signal.send(sender=self.__class__), [(receiver, caller_thread)])


class SignalTransactionTests(TransactionTestCase):
    def test_outer_rollback_undoes_the_save_and_the_signal_receivers_write(self):
        alias = "default"
        samples = Sample.objects.using(alias)
        audits = AuditEntry.objects.using(alias)

        # A committed control shows the receiver's audit write normally persists.
        with transaction.atomic(using=alias):
            committed = samples.create(label="committed")
        self.assertTrue(audits.filter(sample_id=committed.pk).exists())

        class RollbackDemo(Exception):
            pass

        with self.assertRaises(RollbackDemo):
            with transaction.atomic(using=alias):
                rolled_back = samples.create(label="rolled back")
                self.assertTrue(samples.filter(pk=rolled_back.pk).exists())
                self.assertTrue(audits.filter(sample_id=rolled_back.pk).exists())
                raise RollbackDemo

        self.assertFalse(samples.filter(pk=rolled_back.pk).exists())
        self.assertFalse(audits.filter(sample_id=rolled_back.pk).exists())
        self.assertTrue(samples.filter(pk=committed.pk).exists())
        self.assertTrue(audits.filter(sample_id=committed.pk).exists())


class RectangleTests(SimpleTestCase):
    def test_iteration_yields_length_then_width_in_separate_dictionaries(self):
        self.assertEqual(list(Rectangle(4, 2)), [{"length": 4}, {"width": 2}])

    def test_each_iteration_starts_at_length(self):
        rectangle = Rectangle(7, 3)
        first = iter(rectangle)
        self.assertEqual(next(first), {"length": 7})
        self.assertEqual(list(rectangle), [{"length": 7}, {"width": 3}])
        self.assertEqual(list(first), [{"width": 3}])

    def test_dimensions_must_be_integers(self):
        for dimensions in (("4", 2), (4, 2.5), (True, 2)):
            with self.subTest(dimensions=dimensions), self.assertRaises(TypeError):
                Rectangle(*dimensions)
