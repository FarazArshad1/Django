from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.http.response import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Post
from .schemas import PostListOut, PostOut


@require_http_methods(["GET"])
def post_list(request):
    try:
        posts = Post.objects.all().order_by("-id")

        paginator = Paginator(object_list=posts, per_page=10)
        page_number = request.GET.get("page", 1)
        page_obj = paginator.get_page(page_number)

        data = PostListOut(
            posts=[PostOut.model_validate(post) for post in page_obj.object_list],
            total_pages=paginator.num_pages,
            current_page=page_obj.number,
            has_next=page_obj.has_next(),
        )

        return JsonResponse(data.model_dump(mode="json"), safe=False)
    except PageNotAnInteger:
        return HttpResponse("Invalid page number", status=400)
    except EmptyPage:
        return HttpResponse("No more posts available", status=404)
    except Post.DoesNotExist:
        return HttpResponse("No posts found", status=404)
    except ValueError:
        return HttpResponse("Invalid page number", status=400)
    except Exception as e:
        return HttpResponse(f"An error occurred: {str(e)}", status=500)


@require_http_methods(["GET"])
def post_detail(request, id):
    try:
        post = Post.published.get(id=id)
        data = PostOut.model_validate(post)
        return JsonResponse(data.model_dump(mode="json"))
    except Post.DoesNotExist:
        return HttpResponse("Post not found", status=404)
    except Exception as e:
        return HttpResponse(f"An error occurred: {str(e)}", status=500)
