from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from todo.models import Tag, Task


class TaskTests(TestCase):
    def test_ordering_not_done_first_then_newest_first(self):
        now = timezone.now()
        older_todo = Task.objects.create(content="Older todo")
        newer_todo = Task.objects.create(content="Newer todo")
        older_done = Task.objects.create(content="Older done", is_done=True)
        newer_done = Task.objects.create(content="Newer done", is_done=True)

        Task.objects.filter(pk=older_todo.pk).update(
            created_at=now - timedelta(hours=2)
        )
        Task.objects.filter(pk=newer_todo.pk).update(
            created_at=now - timedelta(hours=1)
        )
        Task.objects.filter(pk=older_done.pk).update(
            created_at=now - timedelta(minutes=30)
        )
        Task.objects.filter(pk=newer_done.pk).update(created_at=now)

        response = self.client.get(reverse("todo:task-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["task_list"]),
            [newer_todo, older_todo, newer_done, older_done],
        )

    def test_toggle_complete_and_undo(self):
        task = Task.objects.create(content="Write tests", is_done=False)

        complete_response = self.client.post(
            reverse("todo:task-toggle", args=[task.pk])
        )
        self.assertRedirects(complete_response, reverse("todo:task-list"))
        task.refresh_from_db()
        self.assertTrue(task.is_done)

        undo_response = self.client.post(
            reverse("todo:task-toggle", args=[task.pk])
        )
        self.assertRedirects(undo_response, reverse("todo:task-list"))
        task.refresh_from_db()
        self.assertFalse(task.is_done)


class TagTests(TestCase):
    def test_tag_list_create_update_delete(self):
        create_response = self.client.post(
            reverse("todo:tag-create"), {"name": "home"}
        )
        self.assertRedirects(create_response, reverse("todo:tag-list"))
        tag = Tag.objects.get(name="home")

        list_response = self.client.get(reverse("todo:tag-list"))
        self.assertContains(list_response, "home")

        update_response = self.client.post(
            reverse("todo:tag-update", args=[tag.pk]), {"name": "work"}
        )
        self.assertRedirects(update_response, reverse("todo:tag-list"))
        tag.refresh_from_db()
        self.assertEqual(tag.name, "work")

        delete_response = self.client.post(
            reverse("todo:tag-delete", args=[tag.pk])
        )
        self.assertRedirects(delete_response, reverse("todo:tag-list"))
        self.assertFalse(Tag.objects.filter(pk=tag.pk).exists())

    def test_duplicate_tag_returns_form_error(self):
        Tag.objects.create(name="shop")

        response = self.client.post(
            reverse("todo:tag-create"), {"name": "shop"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("form", response.context)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Tag.objects.filter(name="shop").count(), 1)
