from django import template
from django.core.paginator import EmptyPage, Paginator
from django.http import HttpRequest
from django.http.response import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from pydantic import ValidationError

from .models import Post
from .schemas import PostDetailOut, PostListIn, PostListOut, PostOut
from .utils import printError

register = template.Library()


@register.filter
def post_out(post: Post) -> PostOut:
    return PostOut(
        title=post.title,
        slug=post.slug,
        body=post.body,
        status=post.status,
        publish=post.publish,
        tags=list(post.tags.names()),
    )


@require_http_methods(["GET"])
def post_list(request: HttpRequest):
    try:
        params = PostListIn(**request.GET.dict())
    except ValidationError as e:
        printError(e)
        return HttpResponse("Page Number should be a Integer", status=400)

    try:
        posts = Post.objects.all().order_by("-id")

        paginator = Paginator(object_list=posts, per_page=10)
        page_obj = paginator.page(params.page)

        post_data = [post_out(post) for post in page_obj]

        data = PostListOut(
            posts=post_data,
            total_pages=paginator.num_pages,
            current_page=page_obj.number,
            has_next=page_obj.has_next(),
        )

        return JsonResponse(data.model_dump(mode="json"), safe=False)
    except EmptyPage as e:
        printError(e)
        return HttpResponse("No more posts available", status=404)
    except Exception as e:
        printError(e)
        return HttpResponse("An unexpected error occurred", status=500)


@require_http_methods(["GET"])
def post_detail(request: HttpRequest, id: int):
    try:
        post = Post.published.get(id=id)
        similar_posts = (
            Post.published.filter(tags__name__in=post.tags.names())
            .exclude(pk=post.pk)
            .distinct()[:5]
        )
        data = PostDetailOut(
            **post_out(post).model_dump(),
            similar_posts=[post_out(post) for post in similar_posts],
        )
        return JsonResponse(data.model_dump(mode="json"))
    except Post.DoesNotExist:
        return HttpResponse("Post not found", status=404)
    except Exception as e:
        return HttpResponse(f"An error occurred: {str(e)}", status=500)
