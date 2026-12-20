from django.test import TestCase
from django.urls import reverse

from todo.models import Tag, Task


class TodoTests(TestCase):
    def test_task_ordering_and_toggle(self):
        tag = Tag.objects.create(name="work")
        done_task = Task.objects.create(content="Done task", is_done=True)
        todo_task = Task.objects.create(content="Todo task", is_done=False)
        todo_task.tags.add(tag)

        response = self.client.get(reverse("todo:task-list"))
        self.assertEqual(response.status_code, 200)
        tasks = list(response.context["task_list"])
        self.assertEqual(tasks, [todo_task, done_task])

        toggle_response = self.client.post(
            reverse("todo:task-toggle", args=[todo_task.pk])
        )
        self.assertEqual(toggle_response.status_code, 302)
        todo_task.refresh_from_db()
        self.assertTrue(todo_task.is_done)
        done_task.refresh_from_db()
        self.assertTrue(done_task.is_done)
