from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Post


class PostListViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")

    def test_post_list_empty(self):
        """Returns empty list when no posts exist."""
        response = self.client.get(reverse("blog:post_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"posts": []})

    def test_post_list_returns_posts(self):
        """Returns all posts as JSON."""
        Post.objects.create(
            title="First Post",
            slug="first-post",
            body="Hello",
            status=Post.Status.PUBLISHED,
            author=self.user,
        )
        Post.objects.create(
            title="Draft Post",
            slug="draft-post",
            body="Draft",
            status=Post.Status.DRAFT,
            author=self.user,
        )

        response = self.client.get(reverse("blog:post_list"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data["posts"]), 2)


class PostDetailViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.post = Post.objects.create(
            title="Test Post",
            slug="test-post",
            body="Test body",
            status=Post.Status.PUBLISHED,
            publish=timezone.now(),
            author=self.user,
        )

    def test_post_detail_valid(self):
        """Returns 200 for an existing published post."""
        response = self.client.get(reverse("blog:post_detail", args=[self.post.id]))
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.post.title, response.content.decode())

    def test_post_detail_not_found(self):
        """Returns 404 for a non-existent post."""
        response = self.client.get(reverse("blog:post_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)
        self.assertIn("Post not found", response.content.decode())
