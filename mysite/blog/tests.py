from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Post


class PostListViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.list_url = reverse("blog:post_list")

    def test_post_list_empty(self):
        """Returns empty paginated response when no posts exist."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "posts": [],
                "total_pages": 1,
                "current_page": 1,
                "has_next": False,
            },
        )

    def test_post_list_returns_posts(self):
        """Returns all posts with pagination metadata."""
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

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data["posts"]), 2)
        self.assertEqual(data["total_pages"], 1)
        self.assertEqual(data["current_page"], 1)
        self.assertFalse(data["has_next"])
        titles = {post["title"] for post in data["posts"]}
        self.assertEqual(titles, {"First Post", "Draft Post"})

    def test_post_list_pagination(self):
        """Paginates posts and reports has_next on the first page."""
        for i in range(11):
            Post.objects.create(
                title=f"Post {i}",
                slug=f"post-{i}",
                body="Body",
                status=Post.Status.PUBLISHED,
                author=self.user,
            )

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data["posts"]), 10)
        self.assertEqual(data["total_pages"], 2)
        self.assertEqual(data["current_page"], 1)
        self.assertTrue(data["has_next"])

        response = self.client.get(self.list_url, {"page": 2})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data["posts"]), 1)
        self.assertEqual(data["current_page"], 2)
        self.assertFalse(data["has_next"])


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
        self.post.tags.add("django", "python")

    def test_post_detail_valid(self):
        """Returns JSON for an existing published post."""
        response = self.client.get(reverse("blog:post_detail", args=[self.post.id]))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["title"], self.post.title)
        self.assertEqual(data["slug"], self.post.slug)
        self.assertEqual(data["body"], self.post.body)
        self.assertEqual(data["status"], Post.Status.PUBLISHED)
        self.assertEqual(data["similar_posts"], [])

    def test_post_detail_similar_posts(self):
        """Returns published posts that share tags, excluding the current post."""
        similar = Post.objects.create(
            title="Similar Post",
            slug="similar-post",
            body="Similar body",
            status=Post.Status.PUBLISHED,
            author=self.user,
        )
        similar.tags.add("django", "web")
        Post.objects.create(
            title="Unrelated Post",
            slug="unrelated-post",
            body="Other body",
            status=Post.Status.PUBLISHED,
            author=self.user,
        ).tags.add("rust")
        Post.objects.create(
            title="Draft Similar",
            slug="draft-similar",
            body="Draft body",
            status=Post.Status.DRAFT,
            author=self.user,
        ).tags.add("django")

        response = self.client.get(reverse("blog:post_detail", args=[self.post.id]))
        self.assertEqual(response.status_code, 200)
        similar_posts = response.json()["similar_posts"]
        self.assertEqual(len(similar_posts), 1)
        self.assertEqual(similar_posts[0]["title"], "Similar Post")

    def test_post_detail_draft_not_found(self):
        """Returns 404 for a draft post (published manager only)."""
        draft = Post.objects.create(
            title="Draft",
            slug="draft",
            body="Draft body",
            status=Post.Status.DRAFT,
            author=self.user,
        )
        response = self.client.get(reverse("blog:post_detail", args=[draft.id]))
        self.assertEqual(response.status_code, 404)
        self.assertIn("Post not found", response.content.decode())

    def test_post_detail_not_found(self):
        """Returns 404 for a non-existent post."""
        response = self.client.get(reverse("blog:post_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)
        self.assertIn("Post not found", response.content.decode())
